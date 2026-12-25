"""Neutral local Git/source tests, never contacting an actual engine or game asset."""
import hashlib,json,os
from pathlib import Path
import shutil,subprocess,sys,tempfile,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import engine_shader_sync as sync


def git(repo,*args):return subprocess.check_output(['git','-C',str(repo),*args],stderr=subprocess.DEVNULL,text=True).strip()


class ShaderSync(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='neutral-engine-shader-sync-');self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.engine=self.root/'VICE';self.engine.mkdir();git(self.engine,'init','-q')
        git(self.engine,'config','user.name','Neutral');git(self.engine,'config','user.email','neutral@example.invalid');git(self.engine,'remote','add','origin',sync.OFFICIAL)
        p=self.engine/'assets'/'shaders';p.mkdir(parents=True)
        self.old={n:('old '+n).encode() for n in sync.NAMES}; self.latest={n:('new '+n).encode() for n in sync.NAMES}
        for n,data in self.old.items():(p/n).write_bytes(data)
        git(self.engine,'add','.');git(self.engine,'commit','-qm','previous synthetic engine');self.old_sha=git(self.engine,'rev-parse','HEAD')
        for n,data in self.latest.items():(p/n).write_bytes(data)
        git(self.engine,'add','.');git(self.engine,'commit','-qm','next synthetic engine');self.new_sha=git(self.engine,'rev-parse','HEAD')
        git(self.engine,'update-ref','refs/remotes/origin/main',self.new_sha)
        self.consumer=self.root/'CRASHOUT';(self.consumer/'tools'/'brickell_shaders').mkdir(parents=True)
        for n,data in self.old.items():(self.consumer/'tools'/'brickell_shaders'/n).write_bytes(data)
        self.project_old=b'neutral earlier first-block source';project=self.consumer/sync.PROJECT_SURFACE;project.parent.mkdir(parents=True);project.write_bytes(self.project_old)
        guard=patch.object(sync,'LEGACY_PROJECT_SURFACE_SHA256',sync.sha(self.project_old));guard.start();self.addCleanup(guard.stop)
        self.lock={'version':1,'repository':sync.OFFICIAL,'revision':self.old_sha,'baseline':self.old_sha,'status':'synthetic',
                   'district_shaders':{n:{'sha256':sync.sha(d),'migrate_from':['a'*64]} for n,d in self.old.items()}}
        self.write_lock(self.lock)
    def write_lock(self,data):(self.consumer/'vice.lock.json').write_text(json.dumps(data))
    def test_prepare_new_directory_exact_source_and_old_approved_migration_only(self):
        before=(self.consumer/'vice.lock.json').read_bytes();out=self.root/'review'
        r=sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',out)
        self.assertEqual(r['status'],'DEV_SOURCE_PREPARATION_ONLY');self.assertEqual(r['engine_tree'],git(self.engine,'rev-parse','HEAD^{tree}'))
        self.assertEqual((self.consumer/'vice.lock.json').read_bytes(),before)
        prepared=sync.read_lock(out/'vice.lock.json');self.assertEqual(prepared['revision'],self.new_sha)
        self.assertEqual(prepared['engine_version'],'0.1.0')
        for n in sync.NAMES:
            self.assertEqual((self.consumer/'tools'/'brickell_shaders'/n).read_bytes(),self.old[n])
            self.assertEqual((out/'tools'/'brickell_shaders'/n).read_bytes(),self.latest[n])
            self.assertEqual(prepared['district_shaders'][n]['migrate_from'],['a'*64,sync.sha(self.old[n]),*([sync.sha(self.project_old)] if n==sync.NAMES[0] else [])])
        self.assertEqual((out/sync.PROJECT_SURFACE).read_bytes(),self.latest[sync.NAMES[0]])
        self.assertEqual((self.consumer/sync.PROJECT_SURFACE).read_bytes(),self.project_old)
        self.assertEqual(sync.verify_versioned(out,self.engine)['status'],'EXACT_VERSIONED_STOCK_SHADER_SYNC')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',out)
    def test_hold_stale_source_custom_copy_or_new_lock_without_synced_shaders(self):
        self.assertEqual(sync.verify_versioned(self.consumer,self.engine)['status'],'LEGACY_UNVERSIONED_LOCK_NOT_NEW_ENGINE_EVIDENCE')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.old_sha,'0.1.0',self.root/'stale')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',self.consumer/'inside')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',self.engine/'inside')
        modified=self.consumer/'tools'/'brickell_shaders'/sync.NAMES[0];modified.write_bytes(b'custom local shader')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',self.root/'modified')
        modified.write_bytes(self.old[sync.NAMES[0]])
        project=self.consumer/sync.PROJECT_SURFACE;project.write_bytes(b'unknown first block source')
        with self.assertRaises(ValueError):sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',self.root/'custom-project')
        project.write_bytes(self.project_old)
        self.write_lock({**self.lock,'revision':self.new_sha,'engine_version':'0.1.0'})
        with self.assertRaises(ValueError):sync.verify_versioned(self.consumer,self.engine)
        self.assertFalse((self.root/'modified').exists())
        git(self.engine,'remote','set-url','origin','https://example.invalid/VICE.git')
        with self.assertRaises(ValueError):sync.verify_versioned(self.consumer,self.engine)
    def test_lock_type_and_full_baseline_fail_closed(self):
        for mutation in (True, 1.0, "1"):
            self.write_lock({**self.lock,'version':mutation})
            with self.assertRaises(ValueError):sync.read_lock(self.consumer/'vice.lock.json')
        self.write_lock({**self.lock,'baseline':'short'})
        with self.assertRaises(ValueError):sync.read_lock(self.consumer/'vice.lock.json')
        self.write_lock([])
        with self.assertRaises(ValueError):sync.read_lock(self.consumer/'vice.lock.json')
    def test_cli_source_association_hold_edited_shader_wrong_head_missing_cache(self):
        out=self.root/'review';sync.prepare(self.consumer,self.engine,self.new_sha,'0.1.0',out)
        build=self.root/'build';(build/'tools'/'vice_cli').mkdir(parents=True);cli=build/'tools'/'vice_cli'/'vice';cli.write_bytes(b'not executable; metadata only')
        with self.assertRaises(ValueError):sync.verify_built_cli(out,cli)
        (build/'CMakeCache.txt').write_text('CMAKE_HOME_DIRECTORY:INTERNAL='+str(self.engine)+'\n')
        sync.verify_built_cli(out,cli)
        modified=self.engine/'assets'/'shaders'/sync.NAMES[0];modified.write_bytes(b'unreviewed checked out source')
        with self.assertRaises(ValueError):sync.verify_built_cli(out,cli)
        modified.write_bytes(self.latest[sync.NAMES[0]])
        git(self.engine,'checkout','--detach',self.old_sha)
        with self.assertRaises(ValueError):sync.verify_built_cli(out,cli)

if __name__=='__main__':unittest.main(verbosity=2)
