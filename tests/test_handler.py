import json
import unittest
from app.handler import records


class TestEventParsing(unittest.TestCase):
    def event(self, body):
        return {"Records": [{"body": json.dumps(body)}]}

    def test_s3_notification_decodes_key(self):
        message = {"Records": [{"s3": {"bucket": {"name": "b"}, "object": {
            "key": "incoming%2Fhello+world.txt", "size": 42, "eTag": "abc"
        }}}]}
        result = list(records(self.event(message)))
        self.assertEqual(result[0]["object_id"], {"S": "b/incoming/hello world.txt"})
        self.assertEqual(result[0]["size"], {"N": "42"})
        self.assertEqual(result[0]["etag"], {"S": "abc"})

    def test_s3_test_notification(self):
        self.assertEqual(list(records(self.event({"Event": "s3:TestEvent"}))), [])

    def test_invalid_body_is_not_silently_discarded(self):
        with self.assertRaises((ValueError, KeyError)):
            list(records({"Records": [{"body": "invalid"}]}))


if __name__ == "__main__":
    unittest.main()
