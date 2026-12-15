"""Bounded, read-only preservation of the original ordered outbox page digest."""
import contextlib
import hashlib
import json
import os
import re
import selectors
import signal
import subprocess

from controller import DeploymentHold, require

# The outer flock, when used, belongs to this relay in the PostgreSQL
# container. It outlives the psql frontend. Never signal a server process.
RELAY = r"""
set -eu
umask 077
export PGCONNECT_TIMEOUT=5
export PGOPTIONS='-c statement_timeout=19000 -c default_transaction_read_only=on -c client_connection_check_interval=250'
dir=$(mktemp -d)
child=''
fifo_fd=''
backend=''
birth=''
# Fixed Linux PostgreSQL container shares the backend's PID namespace.
process_birth() {
    local backend=$1
    if [ ! -d "/proc/$backend" ]; then
        if [ -r /proc/self/stat ]; then echo gone; else echo unknown; fi
        return
    fi
    # Strip through the closing comm parenthesis (comm may contain spaces).
    local stat tail ticks
    if ! IFS= read -r stat <"/proc/$backend/stat"; then echo unknown; return; fi
    tail=${stat##*) }
    set -- $tail
    ticks=${20:-}
    case "$ticks" in ''|*[!0-9]*) echo unknown;; *)
        if [ "$1" = Z ]; then echo gone; else echo "$ticks"; fi;;
    esac
}
wait_for_exit() {
    local pid=$1 started=$2
    while :; do
        case "$(process_birth "$pid")" in gone) return;; unknown|"$started") sleep .05;; *) return;; esac
    done
}
postmaster=$(head -n1 "$PGDATA/postmaster.pid")
case "$postmaster" in ''|*[!0-9]*) exit 75;; esac
master_birth=$(process_birth "$postmaster")
case "$master_birth" in ''|*[!0-9]*) exit 75;; esac
children() {
    # The kernel's task/children listing can omit a surviving child when a
    # sibling exits during traversal. Enumerate PID directories instead. The
    # frontend has exited before the cleanup scan, so a surviving authenticated
    # backend is already present. Refuse an incomplete procfs observation.
    local file pid stat tail parent ticks
    [ -r /proc/self/stat ] && [ -r /proc/1/stat ] || return 1
    for file in /proc/[0-9]*/stat; do
        pid=${file#/proc/}
        pid=${pid%/stat}
        if ! { IFS= read -r stat <"$file"; } 2>/dev/null; then
            [ ! -d "/proc/$pid" ] && continue
            return 1
        fi
        tail=${stat##*) }
        set -- $tail
        parent=${2:-}
        ticks=${20:-}
        case "$parent" in ''|*[!0-9]*) return 1;; esac
        case "$ticks" in ''|*[!0-9]*) return 1;; esac
        if [ "$parent" = "$postmaster" ] && [ "$1" != Z ]; then
            printf '%s\n' "$pid"
        fi
    done
}
# If startup is interrupted before pg_backend_pid() returns, an authenticated
# client can still exist. Keep possible new postmaster children excluded; no
# query other than the PID handshake has been supplied at that point.
baseline=' '
initial=$(children)
for pid in $initial; do
    identity=$(process_birth "$pid")
    case "$identity" in gone|unknown) ;; *) baseline="$baseline$pid:$identity ";; esac
done
cleanup() {
    trap '' HUP INT TERM
    if [ -n "$child" ]; then
        kill -INT "$child" 2>/dev/null || :
        if [[ ${fifo_fd:-} =~ ^[0-9]+$ ]]; then exec {fifo_fd}>&-; fifo_fd=''; fi
        wait "$child" 2>/dev/null || :
        if [ -n "$birth" ]; then
            wait_for_exit "$backend" "$birth"
        else
            # The frontend is gone. A connection it authenticated must already
            # have a server child. Include unrelated newcomers conservatively.
            while ! possible=$(children); do
                [ "$(process_birth "$postmaster")" = gone ] && break
                sleep .05
            done
            for pid in ${possible:-}; do
                identity=$(process_birth "$pid")
                while [ "$identity" = unknown ]; do sleep .05; identity=$(process_birth "$pid"); done
                case "$identity" in gone) continue;; esac
                case "$baseline" in *" $pid:$identity "*) continue;; esac
                wait_for_exit "$pid" "$identity"
            done
        fi
    elif [ -n "$birth" ]; then
        wait_for_exit "$backend" "$birth"
    fi
    rm -f "$dir/in" "$dir/backend"
    rmdir "$dir"
}
trap cleanup EXIT
# An interrupt during the short private handshake must not discard the identity
# before the serialized cleanup can see it.
stopping=0
trap 'stopping=1' HUP INT TERM
mkfifo "$dir/in"
"$@" <"$dir/in" &
child=$!
exec {fifo_fd}>"$dir/in"
rm "$dir/in"
# psql writes precisely its own backend PID privately, before the controller
# can supply an expensive statement. Only this shell owns this directory.
printf '%s %s\n' 'SELECT pg_backend_pid() \g' "$dir/backend" >&"$fifo_fd"
for tick in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30; do
    [ -s "$dir/backend" ] && break
    kill -0 "$child" 2>/dev/null || exit 75
    sleep .2
done
read -r backend <"$dir/backend" || exit 75
case "$backend" in ''|*[!0-9]*) exit 75;; esac
birth=$(process_birth "$backend")
case "$birth" in ''|*[!0-9]*) birth=''; exit 75;; esac
[ "$stopping" = 0 ] || exit 74
trap 'exit 74' HUP INT TERM
while IFS= read -r -t 20 line; do
    printf '%s\n' "$line" >&"$fifo_fd"
    if [ "$line" = '\q' ]; then
        if [[ ${fifo_fd:-} =~ ^[0-9]+$ ]]; then exec {fifo_fd}>&-; fifo_fd=''; fi
        wait "$child"
        child=''
        exit 0
    fi
done
exit 74
"""
END = b'__tradebot_inventory_response__\n'
# Allow a server statement's 19s timeout and an orderly physical disconnect
# even if the caller's global work deadline is approaching.
CLEANUP_SECONDS = 23


def work_time(budget, maximum=20):
    remaining = budget.timeout() - CLEANUP_SECONDS
    require(remaining > 0, 'deadline_exceeded')
    return min(maximum, remaining)


@contextlib.contextmanager
def psql_channel(args, budget, env, verify_cleanup):
    """One physical session. Each response has 20s and 64 KiB, the caller owns the total budget."""
    work_time(budget)
    child = subprocess.Popen(args, env=env, bufsize=0, start_new_session=True,
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    done = False
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(child.stdout, selectors.EVENT_READ)
            selector.register(child.stderr, selectors.EVENT_READ)

            def exchange(sql):
                # One bounded message fits in an empty pipe. No next query is
                # queued until this response and its complete marker are verified.
                message = (sql + '\n\\echo ' + END.decode()).encode()
                require(len(message) <= 4096, 'child_io_bound')
                deadline = budget.clock() + work_time(budget)
                require(child.stdin.write(message) == len(message), 'child_failed')
                reply = bytearray()
                while not reply.endswith(END):
                    remaining = min(work_time(budget), deadline - budget.clock())
                    require(remaining > 0, 'child_deadline_exceeded')
                    for ready, _ in selector.select(min(remaining, .25)):
                        part = os.read(ready.fd,8192)
                        require(part and ready.fileobj is child.stdout, 'outbox_psql_failed')
                        reply.extend(part)
                        require(len(reply) <= 65536, 'child_output_bound')
                require(budget.clock() < deadline, 'child_deadline_exceeded')
                return [json.loads(line) for line in reply[:-len(END)].splitlines()]

            yield exchange
            child.stdin.write(b'\\q\n')
            child.stdin.close()
            # No commands remain in flight after the last response.
            require(child.wait(timeout=budget.timeout(2)) == 0, 'outbox_psql_failed')
            done = True
    except (BrokenPipeError, ValueError, subprocess.TimeoutExpired) as exc:
        raise DeploymentHold('outbox_psql_failed') from exc
    finally:
        if not child.stdin.closed:
            child.stdin.close()
        try:
            if not done:
                try:
                    # When the Docker attach frontend has been killed, its exit
                    # code says nothing about the physical connection. The same
                    # independent flock must reopen before cleanup is accepted.
                    child.wait(timeout=budget.timeout(.5))
                except (subprocess.TimeoutExpired, DeploymentHold):
                    pass
                try:
                    verify_cleanup()
                except (DeploymentHold, subprocess.TimeoutExpired) as exc:
                    raise DeploymentHold('outbox_reader_cleanup_unproven') from exc
                finally:
                    if child.poll() is None:
                        try:
                            os.killpg(child.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        child.wait(timeout=2)
        finally:
            child.stdout.close()
            child.stderr.close()


def _page(number):
    # PostgreSQL bigint division truncates toward zero, including at -2**63.
    return number // 1024 if number >= 0 else -((-number) // 1024)


MANIFEST_ROWS = 4096
MANIFEST_FETCH = 128
HASH_PAGES = 4


def _manifest_chunks(exchange, allowed_origins):
    # Primary-key keyset chunks bound the manifest's aggregation BEFORE its
    # first FETCH. No full composite is touched until the whole manifest passes.
    after = None
    while True:
        predicate = '' if after is None else f"WHERE id > '{after}'::bigint"
        declare = f"""DECLARE outbox_manifest NO SCROLL CURSOR FOR
            WITH ids AS MATERIALIZED (
                SELECT id,origin_id FROM ops.outbox {predicate} ORDER BY id LIMIT {MANIFEST_ROWS}
            ), ranges AS MATERIALIZED (
                SELECT origin_id,id/1024 AS page,min(id) AS lo,max(id) AS hi,count(*) AS n
                FROM ids GROUP BY origin_id,id/1024
            )
            SELECT item FROM (
                SELECT 0 AS kind,NULL::text AS origin_id,NULL::bigint AS page,
                    (SELECT json_build_array(min(id),max(id),count(*)) FROM ids) AS item
                UNION ALL SELECT 1,origin_id,page,json_build_array(origin_id,page,lo,hi,n) FROM ranges
            ) descriptors ORDER BY kind,origin_id COLLATE "C" NULLS FIRST,page;"""
        require(exchange(declare) == [], 'outbox_snapshot_invalid')
        header = exchange('FETCH FORWARD 1 FROM outbox_manifest;')
        require(isinstance(header,list) and len(header)==1 and isinstance(header[0],list)
                and len(header[0])==3,'outbox_inventory_invalid')
        low,high,total = header[0]
        require(type(total) is int and 0<=total<=MANIFEST_ROWS,'outbox_inventory_invalid')
        if total:
            require(type(low) is int and type(high) is int and -(2**63)<=low<=high<2**63
                    and total<=high-low+1 and (after is None or after<low),'outbox_inventory_invalid')
        else:
            require(low is None and high is None,'outbox_inventory_invalid')
        seen=0;minimum=maximum=previous=None;descriptors=[]
        while True:
            batch=exchange(f'FETCH FORWARD {MANIFEST_FETCH} FROM outbox_manifest;')
            require(isinstance(batch,list) and len(batch)<=MANIFEST_FETCH,'outbox_inventory_invalid')
            if not batch:break
            for row in batch:
                require(isinstance(row,list) and len(row)==5,'outbox_inventory_invalid')
                origin,page,lo,hi,n=row
                require(type(origin) is str and origin in allowed_origins
                        and re.fullmatch('[a-z][a-z0-9-]{0,100}',origin),'unexpected_outbox_origin')
                require(all(type(v) is int for v in (page,lo,hi,n)) and total>0
                        and low<=lo<=hi<=high and _page(lo)==_page(hi)==page
                        and 0<n<=min(hi-lo+1,total-seen),'outbox_inventory_invalid')
                key=(origin,page)
                require(previous is None or previous<key,'outbox_inventory_invalid')
                previous=key;seen+=n
                minimum=lo if minimum is None else min(minimum,lo)
                maximum=hi if maximum is None else max(maximum,hi)
                descriptors.append(row)
        require(seen==total and (not total or (minimum,maximum)==(low,high)),
                'outbox_inventory_invalid')
        require(exchange('CLOSE outbox_manifest;')==[],'outbox_snapshot_invalid')
        if total:yield low,high,total,descriptors
        if total<MANIFEST_ROWS:break
        after=high


def _hash_pages(exchange, descriptors):
    # Every origin is already ASCII/allowlist checked; all numeric literals are
    # validated signed bigint values. Quoted casts also handle MIN_BIGINT.
    values=','.join("('"+origin+"'::text,"+','.join("'"+str(v)+"'::bigint" for v in (page,lo,hi,n))+")"
                    for origin,page,lo,hi,n in descriptors)
    sql=f"""SELECT json_build_array(d.origin_id,d.page,d.lo,d.hi,d.n,h.n,h.pending,h.hash)
        FROM (VALUES {values}) AS d(origin_id,page,lo,hi,n)
        CROSS JOIN LATERAL (
            WITH hashes AS MATERIALIZED (
                SELECT o.id,o.acknowledged_at IS NULL AS pending,
                    encode(sha256(convert_to(to_jsonb(o)::text,'UTF8')),'hex') AS hash
                FROM ops.outbox o WHERE o.origin_id=d.origin_id AND o.id BETWEEN d.lo AND d.hi
            ) SELECT count(*) AS n,count(*) FILTER (WHERE pending) AS pending,
                encode(sha256(convert_to(string_agg(hash,'' ORDER BY id),'UTF8')),'hex') AS hash
              FROM hashes
        ) h ORDER BY d.origin_id COLLATE "C",d.page;"""
    rows=exchange(sql)
    require(isinstance(rows,list) and len(rows)==len(descriptors),'outbox_inventory_invalid')
    return rows


def _summary():
    return dict(first=None,last=None,rows=0,origins={})


def _summarize(summary, previous_pages, chunk):
    low,high,total,descriptors=chunk
    if summary['first'] is None:summary['first']=low
    summary['last']=high;summary['rows']+=total
    for origin,page,lo,hi,n in descriptors:
        value=summary['origins'].setdefault(origin,dict(rows=0,pages=0))
        previous=previous_pages.get(origin)
        require(previous is None or previous<=page,'outbox_inventory_invalid')
        if previous!=page:value['pages']+=1
        previous_pages[origin]=page;value['rows']+=n
        require(0<value['pages']<=value['rows']<2**63,'outbox_inventory_invalid')


def outbox_digests(exchange, allowed_origins):
    require(exchange("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY; SET LOCAL statement_timeout='19s';") == [],
            'outbox_snapshot_invalid')
    # Pass1 validates every origin before any full composite is hashed. Only
    # per-origin totals/last page survive each fixed-size PK chunk.
    manifest=_summary();previous={}
    for chunk in _manifest_chunks(exchange,allowed_origins):_summarize(manifest,previous,chunk)
    # Pass2 keeps one global signed-ID bucket (at most one entry per allowed
    # origin), plus four hash requests. Sparse IDs cannot grow a global list.
    observed=_summary();previous={};groups={};folds={};page_counts={};last_pages={}
    current_page=None;bucket={};pending_pages=[]
    def hash_pending():
        if not pending_pages:return
        batch=sorted(pending_pages,key=lambda row:(row[0],row[1]))
        for expected,row in zip(batch,_hash_pages(exchange,batch)):
            require(isinstance(row,list) and len(row)==8 and row[:5]==expected
                    and all(type(v) is int for v in row[1:7]),'outbox_inventory_invalid')
            origin,page,lo,hi,n,actual,pending,page_hash=row
            require(actual==n and 0<=pending<=n and isinstance(page_hash,str)
                    and re.fullmatch('[a-f0-9]{64}',page_hash),'outbox_inventory_invalid')
            require(origin in manifest['origins'] and (origin not in last_pages or last_pages[origin]<page),
                    'outbox_inventory_invalid')
            last_pages[origin]=page;page_counts[origin]=page_counts.get(origin,0)+1
            value=groups.setdefault(origin,dict(count=0,pending=0))
            value['count']+=actual;value['pending']+=pending
            require(value['count']<=manifest['origins'][origin]['rows'] and value['pending']<=10000,
                    'outbox_inventory_invalid')
            folds.setdefault(origin,hashlib.sha256()).update(page_hash.encode('ascii'))
        pending_pages.clear()
    def flush_bucket():
        for origin in sorted(bucket):
            pending_pages.append(bucket[origin])
            if len(pending_pages)==HASH_PAGES:hash_pending()
        bucket.clear()
    for chunk in _manifest_chunks(exchange,allowed_origins):
        _summarize(observed,previous,chunk)
        for row in sorted(chunk[3],key=lambda row:(row[1],row[0])):
            origin,page,lo,hi,n=row
            if current_page is not None and page!=current_page:
                require(current_page<page,'outbox_inventory_invalid');flush_bucket()
            current_page=page
            if origin in bucket:
                old=bucket[origin];require(old[3]<lo,'outbox_inventory_invalid')
                old[3]=hi;old[4]+=n;require(old[4]<=hi-old[2]+1,'outbox_inventory_invalid')
            else:bucket[origin]=list(row)
    require(observed==manifest,'outbox_inventory_invalid')
    flush_bucket();hash_pending()
    require(set(groups)==set(manifest['origins']),'outbox_inventory_invalid')
    for origin,value in groups.items():
        require(value['count']==manifest['origins'][origin]['rows']
                and page_counts[origin]==manifest['origins'][origin]['pages'],'outbox_inventory_invalid')
        value['digest']=folds[origin].hexdigest()
    require(exchange('COMMIT;')==[],'outbox_snapshot_invalid')
    return groups
