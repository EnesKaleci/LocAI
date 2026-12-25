from unittest import TestCase
from unittest.mock import Mock, patch
from pydantic import ValidationError
from fastapi import HTTPException
from backend import desktop as d


class Desktop(TestCase):
    def setUp(self):
        self.request=Mock(headers={"origin":"http://127.0.0.1:8000"})

    def test_rejections(self):
        for steps in [[{"action":"volume","value":101}], [{"action":"volume","value":True}],
                      [{"action":"search","value":"../private"}], [{"action":"cmd"}],
                      [{"action":"chrome","args":"test"}], [{"action":"shot"}]*6,
                      [{"action":"restart"},{"action":"chrome"}]]:
            with self.assertRaises(ValidationError):
                d.Plan(steps=steps)
        with self.assertRaises(HTTPException):
            d.run(d.Plan(steps=[{"action":"stats"}]),Mock(headers={}))

    def test_cancel_and_sequence(self):
        plan=d.Plan(steps=[{"action":"chrome"},{"action":"volume","value":30},{"action":"discord"}])
        with patch.object(d,"approve",return_value=False) as yes, patch.object(d,"execute",return_value="ok") as execute:
            d.run(plan,self.request)
            execute.assert_not_called()
            yes.return_value=True
            d.run(plan,self.request)
            self.assertEqual([c.args[0] for c in execute.call_args_list],plan.steps)

    def test_timer(self):
        with patch.object(d.threading,"Timer") as timer,patch.object(d.subprocess,"Popen") as proc,patch.object(d,"pending",None):
            d.schedule("shutdown")
            self.assertEqual(timer.call_args.args[0],30)
            job=d.pending
            d.cancel(self.request)
            d.fire(job)
            proc.assert_not_called()
            self.assertEqual(d.countdown(),{})
            d.schedule("restart")
            d.fire(d.pending)
            self.assertEqual(proc.call_args.args[0][1:],["/r","/t","0"])

    def test_launchers(self):
        with patch.object(d.subprocess,"Popen") as proc,patch.object(d.os,"startfile") as start:
            for name,(_,args) in d.APPS.items():
                d.execute(d.Step(action=name))
                proc.assert_called_with(args,cwd=d.WIN,shell=False)
            for name,(_,uri) in d.GAMES.items():
                d.execute(d.Step(action=name))
                start.assert_called_with(uri)

    def test_audio_and_capture(self):
        with patch("pycaw.pycaw.AudioUtilities.GetSpeakers") as speakers:
            v=speakers.return_value.EndpointVolume
            v.GetMasterVolumeLevelScalar.return_value=.95
            d.audio(d.Step(action="up"))
            v.SetMasterVolumeLevelScalar.assert_called_with(1,None)
            d.audio(d.Step(action="volume",value=30))
            v.SetMasterVolumeLevelScalar.assert_called_with(.3,None)
        with patch("PIL.ImageGrab.grab") as grab:
            d.execute(d.Step(action="shot"))
            grab.return_value.save.assert_called_once()
