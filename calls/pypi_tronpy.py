from lib import *
from tronpy import Tron
from tronpy.keys import PrivateKey
from tronpy.providers import HTTPProvider

key = step("PrivateKey.fromhex", lambda: PrivateKey.fromhex(KEY))
step("own address is right", lambda: same(key.public_key.to_base58check_address()))
step("sign_msg", lambda: key.sign_msg(b"test"))
client = step("new client", lambda: Tron(HTTPProvider(NODE)))
step("address from phrase", lambda: client.generate_address_from_mnemonic(PHRASE))
step("generate_address with key", lambda: client.generate_address(key))
signed = step("build and sign TRX transfer", lambda: client.trx.transfer(ADDRESS, TO, 1000).fee_limit(1_000_000).build().sign(key))
step("send TRX transfer", lambda: signed.broadcast())
step("sign token transfer", lambda: client.get_contract(TO).functions.transfer(TO, 1).with_owner(ADDRESS).fee_limit(1_000_000).build().sign(key).broadcast())
finish()
