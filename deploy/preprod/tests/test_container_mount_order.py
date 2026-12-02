"""Mount API ordering is not identity; every complete record still is."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from linux_actions import LinuxActions,canonical_mounts


class MountIdentity(unittest.TestCase):
    def setUp(self):
        self.mounts=[dict(Type='bind',Source='/secret/a',Destination='/run/a',RW=False,
                          Propagation='rprivate'),
                     dict(Type='volume',Name='data',Source='/volume',Destination='/data',RW=True)]
        self.row=dict(Id='same',Image='same',Config={'exact':True},Mounts=self.mounts,
                      HostConfig={'Memory':512,'RestartPolicy':{'Name':'no'}},
                      NetworkSettings={'Networks':{'private':{}}})

    def test_reordering_keeps_every_field_and_multiplicity(self):
        other=self.row|{'Mounts':list(reversed(self.mounts))}
        self.assertTrue(LinuxActions._unchanged_container(self.row,other))
        self.assertEqual(canonical_mounts(self.mounts),canonical_mounts(other['Mounts']))
        for changed in (self.mounts[:-1],self.mounts+[self.mounts[0]]):
            self.assertFalse(LinuxActions._unchanged_container(self.row,self.row|{'Mounts':changed}))

    def test_actual_mount_changes_still_refuse(self):
        for key,value in (('Type','volume'),('Source','/other'),('Destination','/other'),
                          ('RW',True),('Propagation','shared'),('new_field','unexpected')):
            with self.subTest(field=key):
                changed=deepcopy(self.mounts);changed[0][key]=value
                self.assertFalse(LinuxActions._unchanged_container(self.row,self.row|{'Mounts':changed}))
        changed=deepcopy(self.mounts);changed[1]['Name']='other-volume'
        self.assertFalse(LinuxActions._unchanged_container(self.row,self.row|{'Mounts':changed}))

    def test_nonmount_identity_is_unchanged_by_normalization(self):
        for key,value in (('Id','replacement'),('Image','replacement'),('Config',{})):
            self.assertFalse(LinuxActions._unchanged_container(self.row,self.row|{key:value}))


if __name__=='__main__':unittest.main()
