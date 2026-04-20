import unittest
from rebind.mapper import Mapper
from rebind.config import Config

class MapperNamingTest(unittest.TestCase):
    def test_naming_styles(self):
        config = Config._from_dict({
            "global_rules": [
                {"name": "hal_(.*)_init", "rename": "PascalCase:\\1_controller"},
                {"name": "HAL_(.*)_Init", "rename": "StudlyCaps:\\1_controller"},
                {"name": "UART_(.*)", "rename": "SNAKE_CASE:uart_\\1"},
                {"name": "get_(.*)", "rename": "camelCase:\\1"},
                {"name": "ST_(.*)", "rename": "snake_case:\\1"},
            ]
        })
        mapper = Mapper(config)
        
        # PascalCase
        self.assertEqual(mapper.map_name("hal_usb_init"), "UsbController")
        # StudlyCaps (alias)
        self.assertEqual(mapper.map_name("HAL_usb_Init"), "UsbController")
        # SNAKE_CASE
        self.assertEqual(mapper.map_name("UART_BAUD_RATE"), "UART_BAUD_RATE")
        # camelCase
        self.assertEqual(mapper.map_name("get_baud_rate"), "baudRate")
        # snake_case
        self.assertEqual(mapper.map_name("ST_LowPowerMode"), "low_power_mode")

    def test_split_logic(self):
        mapper = Mapper(Config._from_dict({}))
        
        self.assertEqual(mapper._split_words("UARTInit"), ["UART", "Init"])
        self.assertEqual(mapper._split_words("HTTPClient"), ["HTTP", "Client"])
        self.assertEqual(mapper._split_words("my_lib_func"), ["my", "lib", "func"])
        self.assertEqual(mapper._split_words("SimpleStruct"), ["Simple", "Struct"])
        self.assertEqual(mapper._split_words("u32"), ["u32"])

if __name__ == "__main__":
    unittest.main()
