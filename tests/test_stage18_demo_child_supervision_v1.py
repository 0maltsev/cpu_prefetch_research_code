"""Actual local Linux process ownership; no sockets, hardware or research work."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import patch

R=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R/'tools')]
import stage18_demo_child_supervision_v1 as child


class LifetimeTests(unittest.TestCase):
    def setUp(self):self.previous=child.processes._prctl_get_subreaper();self.life=None
    def tearDown(self):
        if self.life is not None and not self.life._closed:
            try:self.life.close(force_stop=True)
            except child.Error:pass
        self.assertEqual(child.processes._prctl_get_subreaper(),self.previous)
        self.assertFalse(child.processes.ProcfsIdentityModel().direct_children())

    def create(self,body):
        self.life=child.Lifetime()
        p=self.life.spawn([sys.executable,'-B','-c',body],pass_fds=(),environment=dict(PATH='/usr/bin:/bin',LC_ALL='C'))
        return p

    def wait_text(self,text):
        end=time.monotonic()+3
        while text not in self.life._out:
            self.life.drain();self.assertLess(time.monotonic(),end);time.sleep(.01)

    def test_subreaper_owned_before_real_fork_and_restored_after_exit(self):
        actual=subprocess.Popen;observed=[]
        def spawn(*args,**kw):
            observed.append(child.processes._prctl_get_subreaper());return actual(*args,**kw)
        with patch.object(child.subprocess,'Popen',side_effect=spawn):p=self.create('print("SOFTWARE child")')
        result=self.life.close();self.assertEqual(observed,[1]);self.assertEqual(result['returncode'],0)
        self.assertIn('SOFTWARE child',result['stdout']);self.assertTrue(result['cleanup']['leader_reaped'])
        self.assertTrue(result['supervisor_released']);self.assertIs(self.life.close(),result)

    def test_already_forked_child_prevents_late_supervisor_lease(self):
        p=subprocess.Popen([sys.executable,'-B','-c','import time; time.sleep(2)'])
        try:
            with self.assertRaisesRegex(child.processes.SupervisorError,'already owns a child'):child.Lifetime()
        finally:p.terminate();p.wait(timeout=3)

    def test_exited_observation_keeps_leader_unreaped_until_cleanup(self):
        p=self.create('pass');end=time.monotonic()+3
        while not self.life.exited():self.assertLess(time.monotonic(),end);time.sleep(.01)
        self.assertIsNone(p.returncode);self.assertTrue(Path(f'/proc/{p.pid}').exists())
        result=self.life.close();self.assertTrue(result['cleanup']['leader_reaped'])
        self.assertFalse(Path(f'/proc/{p.pid}').exists())

    def test_escaped_descendant_is_reaped_and_abnormal_success_rejected(self):
        self.create('import os,signal; p=os.fork();\nif p==0:\n os.setsid();os.close(1);os.close(2);signal.pause()\nelse: print(p,flush=True)')
        self.wait_text(b'\n');desc=int(self.life._out.decode().strip())
        with self.assertRaisesRegex(child.Error,'abnormal process-family'):self.life.close()
        self.assertTrue(self.life._result['cleanup']['descendants_detected_after_leader_exit'])
        self.assertFalse(Path(f'/proc/{desc}').exists());self.assertTrue(self.life._closed)

    def test_console_overflow_is_bounded_and_child_family_reaped(self):
        self.create('import os;os.write(1,b"x"*1000000)')
        with self.assertRaisesRegex(child.Error,'console bound'):self.life.close()
        result=self.life._result;self.assertLessEqual(len(result['stdout'])+len(result['stderr']),child.CONSOLE_BYTES+1)
        self.assertTrue(result['cleanup']['leader_reaped']);self.assertTrue(result['supervisor_released'])

    def test_unresponsive_native_is_killed_after_finite_grace(self):
        self.create('import signal;signal.signal(signal.SIGTERM,signal.SIG_IGN);print("READY",flush=True);signal.pause()')
        self.wait_text(b'READY')
        with self.assertRaisesRegex(child.Error,'abnormal process-family'):self.life.close(force_stop=True)
        self.assertEqual(self.life._result['returncode'],-signal.SIGKILL);self.assertTrue(self.life._closed)

    def test_failed_spawn_cannot_retry_and_empty_lease_is_restored(self):
        self.life=child.Lifetime()
        with self.assertRaises(FileNotFoundError):self.life.spawn(['/SOFTWARE/no-such-image'],pass_fds=(),environment={})
        with self.assertRaisesRegex(child.Error,'no retry'):self.life.spawn(['/bin/true'],pass_fds=(),environment={})
        self.assertTrue(self.life.close()['supervisor_released'])

    def test_second_spawn_cannot_replace_the_owned_process(self):
        p=self.create('print("one")')
        with self.assertRaisesRegex(child.Error,'no retry'):self.life.spawn(['/bin/true'],pass_fds=(),environment={})
        self.assertIs(self.life.process,p);self.assertEqual(self.life.close()['returncode'],0)

    def test_foreign_thread_cannot_observe_or_close_owned_lifetime(self):
        self.create('pass');errors=[]
        def observe():
            try:self.life.exited()
            except child.Error as error:errors.append(str(error))
        t=threading.Thread(target=observe);t.start();t.join(3)
        self.assertEqual(len(errors),1);self.assertIn('PID/thread',errors[0]);self.life.close()

    def test_close_releases_unused_lifetime_without_spawning(self):
        self.life=child.Lifetime();result=self.life.close()
        self.assertIsNone(result['returncode']);self.assertIsNone(result['cleanup']);self.assertTrue(result['supervisor_released'])

    def test_public_poll_observes_exit_without_reaping_reserved_leader(self):
        p=self.create('pass');end=time.monotonic()+3
        while p.poll() is None:self.assertLess(time.monotonic(),end);time.sleep(.01)
        self.assertIsNone(p.returncode);self.assertIsNotNone(os.waitid(os.P_PID,p.pid,os.WEXITED|os.WNOHANG|os.WNOWAIT))
        self.assertFalse(hasattr(p,'wait'));self.assertFalse(hasattr(p,'communicate'));self.life.close()

    def test_lost_leader_wait_ownership_fails_promptly_and_quarantines(self):
        p=self.create('pass');_,status=os.waitpid(p.pid,0);self.life._process.returncode=os.waitstatus_to_exitcode(status);start=time.monotonic()
        with self.assertRaisesRegex(child.Error,'ownership lost'):self.life.exited()
        with self.assertRaises(child.Error):self.life.close(force_stop=True)
        self.assertLess(time.monotonic()-start,1);self.assertFalse(self.life._result['supervisor_released'])
        self.assertTrue(self.life._lease._active)
        # SOFTWARE test teardown only: independently prove this deliberately
        # reaped, childless fixture is gone before releasing its test lease.
        self.assertFalse(self.life._lease.identity_model.direct_children())
        self.life._lease.close();self.life._selector.close()
        for stream in (self.life._process.stdout,self.life._process.stderr):stream.close()
        self.life._closed=True

    def test_forced_cleanup_preserves_all_pending_eight_kibibyte_diagnostics(self):
        self.create('import os,signal;os.write(1,b"x"*8192);signal.pause()')
        # Wait for the kernel pipe to contain its full diagnostic without consuming it.
        import array,fcntl,termios
        end=time.monotonic()+3;count=array.array('i',[0])
        while count[0]<8192:
            fcntl.ioctl(self.life._process.stdout.fileno(),termios.FIONREAD,count,True)
            self.assertLess(time.monotonic(),end);time.sleep(.01)
        result=self.life.close(force_stop=True);self.assertEqual(result['stdout'],'x'*8192)
        self.assertTrue(result['console_complete'])

    def test_nested_lifetime_fails_instead_of_waiting_for_its_own_lock(self):
        self.life=child.Lifetime()
        with self.assertRaisesRegex(child.Error,'another supervised owner'):child.Lifetime()
        self.life.close()

    def test_foreign_sigchld_handler_is_not_overwritten_or_used(self):
        previous=signal.getsignal(signal.SIGCHLD)
        signal.signal(signal.SIGCHLD,signal.SIG_IGN)
        try:
            with self.assertRaisesRegex(child.Error,'SIGCHLD'):child.Lifetime()
            self.assertEqual(signal.getsignal(signal.SIGCHLD),signal.SIG_IGN)
        finally:signal.signal(signal.SIGCHLD,previous)

    def test_reused_foreign_identity_cannot_receive_any_cleanup_signal(self):
        from dataclasses import replace
        p=self.create('pass');_,status=os.waitpid(p.pid,0);self.life._process.returncode=os.waitstatus_to_exitcode(status)
        foreign=replace(self.life._leader,start_time_ticks=self.life._leader.start_time_ticks+1)
        with patch.object(self.life._lease.identity_model,'identity_for_local_pid',return_value=foreign), \
             patch.object(child.os,'killpg') as signals:
            with self.assertRaises(child.Error):self.life.close(force_stop=True)
        signals.assert_not_called();self.assertFalse(self.life._result['supervisor_released'])
        # Explicit test-only empty-fixture cleanup, never a production fallback.
        self.assertFalse(self.life._lease.identity_model.direct_children());self.life._lease.close()
        for stream in (self.life._process.stdout,self.life._process.stderr):stream.close()
        self.life._selector.close();self.life._closed=True

    def test_reaped_quiescence_after_deadline_retains_facts_but_rejects_success(self):
        self.create('pass');end=time.monotonic()+3
        while not self.life.exited():self.assertLess(time.monotonic(),end);time.sleep(.01)
        actual=child._cleanup
        def expired(*args,**kwargs):kwargs['deadline_ns']=time.monotonic_ns()-1;return actual(*args,**kwargs)
        with patch.object(child,'_cleanup',side_effect=expired),self.assertRaisesRegex(child.Error,'abnormal process-family'):
            self.life.close()
        self.assertTrue(self.life._result['cleanup']['leader_reaped'])
        self.assertTrue(self.life._result['cleanup']['process_group_gone'])
        self.assertTrue(self.life._result['cleanup']['cleanup_deadline_overrun']);self.assertTrue(self.life._closed)


if __name__=='__main__':unittest.main()
