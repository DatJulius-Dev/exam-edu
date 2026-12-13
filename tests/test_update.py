import unittest, tempfile, os
from unittest.mock import patch
from backend import Backend
from store import attempt_items


class Session(dict):
    __setattr__ = dict.__setitem__


class Update(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.env = patch.dict(os.environ, EDUEXAM_DB=cls.tmp.name+'/test.sqlite')
        cls.env.start()
        cls.db=Backend()
        cls.db.setup('pw',True)

    @classmethod
    def tearDownClass(cls):
        cls.env.stop()
        cls.tmp.cleanup()

    def login(self,k,p):
        s=Session()
        self.db.dispatch(s,'login',dict(username=k,password=p))
        return s

    def test_demo(self):
        for eid in ['108','109']:
            items=self.db.get('exam',eid)['items']
            self.assertEqual(len(items),25)
            self.assertEqual(len({q['passage'] for q in items[19:]}),1)
            self.assertTrue(items[24]['passage'])
            self.assertTrue(all(len(q['options'])==4 for q in items))
            self.assertIn('<b><u>',items[0]['content'])
        self.assertEqual(self.db.get('exam','CHUM01')['items'][2]['type'],'tf_group')

    def test_shuffle_and_resume(self):
        s=self.login('hs11a8','Hs@2026!')
        for eid in ('108','109'):
            exam=self.db.get('exam',eid)
            self.assertEqual(attempt_items(dict(exam,shuffleOptions=False)),exam['items'])
            msg=dict(examId=eid)
            a=self.db.dispatch(s,'start',msg)
            self.assertEqual(a['questions'],self.db.dispatch(s,'start',msg)['questions'])
            answers={}
            for q,v in zip(a['questions'],exam['items']):
                self.assertNotIn('correctAnswer',q)
                self.assertNotEqual(q['options'],v['options'])
                answers[q['id']]=q['options'].index(v['options'][v['correctAnswer']])
            result=self.db.dispatch(s,'submit',dict(msg,nonce=a['nonce'],answers=answers,flags={},tabs=0,seq=1))['result']
            self.assertEqual(result['score10'],10)
            self.assertTrue(all(d['isCorrect'] for d in result['details']))

    def test_signup(self):
        self.assertTrue(self.db.dispatch(Session(),'signup',dict(username='new',password='abc',fullName='Bạn A',classId='CLS_11A8',dob='',gender='Nam'))['waiting'])
        with self.assertRaises(ValueError):self.login('new','abc')
        t=self.login('giaovien','Gv@2026!')
        u=next(x for x in self.db.state('giaovien')['users'] if x['username']=='new')
        u['status']='ACTIVE'
        self.db.dispatch(t,'change',dict(users=[dict(id=u['id'],value=u)]))
        self.login('new','abc')

    def test_zero(self):
        with patch.dict(os.environ,EDUEXAM_DB=self.tmp.name+'/empty.sqlite'):
            self.db.setup('pw',True)
            msg={'confirm':'XOA TAT CA','password':'pw'}
            with self.assertRaises(ValueError):self.db.dispatch(self.login('giaovien','Gv@2026!'),'reset',msg)
            a=self.login('admin','pw')
            with self.assertRaises(ValueError):self.db.dispatch(a,'reset',dict(msg,password='bad'))
            self.assertEqual(len(self.db.all('exam')),10)
            self.db.dispatch(a,'reset',msg)
            self.db.setup('pw',True)
            self.login('admin','pw')
            self.assertEqual(list(self.db.all('user')),['admin'])
            for k in ['exam','class','logs','attempt','studyNotes','cheatAlerts']:
                self.assertFalse(self.db.all(k))
