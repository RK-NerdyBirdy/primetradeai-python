import os
import unittest
from unittest.mock import patch, MagicMock

from bot import client as bot_client
from bot.orders import place_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)


class TestValidators(unittest.TestCase):
    def test_validate_symbol_ok(self):
        self.assertEqual(validate_symbol('BTCUSDT'), 'BTCUSDT')

    def test_validate_symbol_invalid(self):
        with self.assertRaises(ValueError):
            validate_symbol('btc-usdt')

    def test_validate_side_ok(self):
        self.assertEqual(validate_side('buy'), 'BUY')

    def test_validate_side_invalid(self):
        with self.assertRaises(ValueError):
            validate_side('long')

    def test_validate_order_type_ok(self):
        self.assertEqual(validate_order_type('stop_limit'), 'STOP_LIMIT')

    def test_validate_order_type_invalid(self):
        with self.assertRaises(ValueError):
            validate_order_type('iceberg')

    def test_validate_quantity_ok(self):
        self.assertEqual(validate_quantity('1.5'), 1.5)

    def test_validate_quantity_invalid(self):
        with self.assertRaises(ValueError):
            validate_quantity('0')

    def test_validate_price_ok(self):
        self.assertEqual(validate_price('12345'), 12345.0)

    def test_validate_price_invalid(self):
        with self.assertRaises(ValueError):
            validate_price('-1')

    def test_validate_stop_price_ok(self):
        self.assertEqual(validate_stop_price('30300'), 30300.0)

    def test_validate_stop_price_invalid(self):
        with self.assertRaises(ValueError):
            validate_stop_price(None)


class TestClient(unittest.TestCase):
    @patch('bot.client.Client')
    def test_create_order_market(self, mock_client_class):
        mock_client = MagicMock()
        mock_client.futures_create_order.return_value = {'orderId': 1, 'status': 'FILLED'}
        mock_client_class.return_value = mock_client

        c = bot_client.BinanceFuturesClient('key', 'secret', testnet=True)
        response = c.create_order(symbol='BTCUSDT', side='BUY', order_type='MARKET', quantity=0.001)

        mock_client.futures_create_order.assert_called_once_with(symbol='BTCUSDT', side='BUY', type='MARKET', quantity=0.001)
        self.assertEqual(response['orderId'], 1)

    @patch('bot.client.Client')
    def test_create_order_limit(self, mock_client_class):
        mock_client = MagicMock()
        mock_client.futures_create_order.return_value = {'orderId': 2, 'status': 'NEW'}
        mock_client_class.return_value = mock_client

        c = bot_client.BinanceFuturesClient('key', 'secret', testnet=True)
        response = c.create_order(symbol='BTCUSDT', side='SELL', order_type='LIMIT', quantity=0.001, price=31000)

        mock_client.futures_create_order.assert_called_once_with(symbol='BTCUSDT', side='SELL', type='LIMIT', quantity=0.001, price=31000, timeInForce='GTC')
        self.assertEqual(response['status'], 'NEW')

    @patch('bot.client.Client')
    def test_create_order_stop_limit(self, mock_client_class):
        mock_client = MagicMock()
        mock_client.futures_create_order.return_value = {'orderId': 3, 'status': 'NEW'}
        mock_client_class.return_value = mock_client

        c = bot_client.BinanceFuturesClient('key', 'secret', testnet=True)
        response = c.create_order(
            symbol='BTCUSDT',
            side='BUY',
            order_type='STOP_LIMIT',
            quantity=0.001,
            price=30500,
            stop_price=30300,
        )

        mock_client.futures_create_order.assert_called_once_with(
            symbol='BTCUSDT',
            side='BUY',
            type='STOP',
            quantity=0.001,
            stopPrice=30300,
            price=30500,
            timeInForce='GTC',
        )
        self.assertEqual(response['orderId'], 3)


class TestOrdersLayer(unittest.TestCase):
    @patch('bot.orders.BinanceFuturesClient')
    def test_place_order_forwards_to_client(self, mock_client_class):
        client = MagicMock()
        client.create_order.return_value = {'orderId': 4, 'status': 'FILLED'}
        mock_client_class.return_value = client

        result = place_order(
            api_key='key',
            api_secret='secret',
            symbol='BTCUSDT',
            side='BUY',
            order_type='MARKET',
            quantity=0.001,
            price=None,
        )

        client.create_order.assert_called_once_with(symbol='BTCUSDT', side='BUY', order_type='MARKET', quantity=0.001, price=None, stop_price=None)
        self.assertEqual(result['status'], 'FILLED')


class TestCLI(unittest.TestCase):
    @patch('sys.argv', ['cli.py', '--symbol', 'BTCUSDT', '--side', 'BUY', '--order-type', 'MARKET', '--quantity', '0.001'])
    def test_parse_args_market(self):
        from cli import parse_args

        args = parse_args()
        self.assertEqual(args.order_type, 'MARKET')
        self.assertEqual(args.symbol, 'BTCUSDT')

    @patch('sys.argv', ['cli.py', '--symbol', 'BTCUSDT', '--side', 'BUY', '--order-type', 'STOP_LIMIT', '--quantity', '0.001', '--price', '30500', '--stop-price', '30300'])
    def test_parse_args_stop_limit(self):
        from cli import parse_args

        args = parse_args()
        self.assertEqual(args.order_type, 'STOP_LIMIT')
        self.assertEqual(args.stop_price, '30300')


if __name__ == '__main__':
    unittest.main()
