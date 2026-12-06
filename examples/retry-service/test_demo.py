from http.client import RemoteDisconnected
import unittest
from demo import running_service, submit


class RetryServiceChecks(unittest.TestCase):
    def test_committed_order_survives_lost_response_without_duplicate(self):
        with running_service() as server:
            with self.assertRaises((RemoteDisconnected, ConnectionResetError)): submit(server)
            status, receipt = submit(server)
            self.assertEqual((status, receipt), (200, {'order_id': 'order-1'}))
            self.assertEqual(len(server.orders), 1)
            self.assertIn('response deliberately dropped after commit',server.events)

    def test_reused_key_with_changed_input_is_rejected(self):
        with running_service() as server:
            server.drop_first_response=False
            self.assertEqual(submit(server)[0],201)
            self.assertEqual(submit(server,body={'product':'notebook','quantity':2})[0],409)
            self.assertEqual(len(server.orders),1)

    def test_invalid_request_has_no_side_effect(self):
        with running_service() as server:
            self.assertEqual(submit(server,key='')[0],400)
            self.assertEqual(submit(server,body={'product':'notebook','quantity':0})[0],400)
            self.assertEqual(server.orders,[])


if __name__ == '__main__': unittest.main()
