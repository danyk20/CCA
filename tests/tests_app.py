import unittest

from app import Domain, parse_schedules

class TestApp(unittest.TestCase):

    def test_parse_hosts(self):
        all_hosts = Domain.parse_hosts('hosts')
        self.assertEqual(len(all_hosts), 2)
        self.assertTrue("dbservers" in all_hosts)
        self.assertEqual(len(all_hosts["dbservers"]), 3)
        self.assertTrue("one.example.com" in all_hosts["dbservers"])
        self.assertTrue("two.example.com" in all_hosts["dbservers"])
        self.assertTrue("three.example.com" in all_hosts["dbservers"])
        self.assertTrue("webservers" in all_hosts)
        self.assertEqual(len(all_hosts["webservers"]), 2)
        self.assertTrue("foo.example.com" in all_hosts["webservers"])
        self.assertTrue("bar.example.com" in all_hosts["webservers"])


    def test_parse_playbook(self):
        schedules = parse_schedules()
        self.assertEqual(len(schedules), 2)
        dbservers_schedule = schedules[0]
        self.assertEqual(len(dbservers_schedule.tasks), 2)
        self.assertEqual(dbservers_schedule.name, "dbservers")
        self.assertEqual(dbservers_schedule.tasks[0].name, "Server uptime")
        self.assertEqual(dbservers_schedule.tasks[0].executable, "uptime")
        self.assertEqual(dbservers_schedule.tasks[1].name, "Server disk usage")
        self.assertEqual(dbservers_schedule.tasks[1].executable, "du -h")
        webservers_schedule = schedules[1]
        self.assertEqual(webservers_schedule.name, "webservers")
        self.assertEqual(len(webservers_schedule.tasks), 3)
        self.assertEqual(webservers_schedule.tasks[0].name, "Start of the measurement")
        self.assertEqual(webservers_schedule.tasks[0].executable, "date")
        self.assertEqual(webservers_schedule.tasks[1].name, "Rest for 5 seconds")
        self.assertEqual(webservers_schedule.tasks[1].executable, "sleep 5")
        self.assertEqual(webservers_schedule.tasks[2].name, "End of the measurement")
        self.assertEqual(webservers_schedule.tasks[2].executable, "date")


if __name__ == '__main__':
    unittest.main()