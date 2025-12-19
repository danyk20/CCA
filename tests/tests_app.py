import unittest

from app import Domain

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


if __name__ == '__main__':
    unittest.main()