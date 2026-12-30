# For tronapi, tronapi-JCO and tronpytool.
import os
from importlib import import_module

from lib import *

name = "tronpytool" if os.environ["PACKAGE"] == "tronpytool" else "tronapi"
library = step("load", lambda: import_module(name))
HttpProvider = getattr(library, "HttpProvider", None) or import_module(name + ".providers.http").HttpProvider
provider = lambda: HttpProvider(NODE)
client = step("new client with key", lambda: library.Tron(full_node=provider(), solidity_node=provider(), event_server=provider(), private_key=KEY, default_address=ADDRESS))
step("own address is right", lambda: same(client.address.from_private_key(KEY).base58))
chain = getattr(client, "trx", None) or client.Chain
transfer = step("build TRX transfer", lambda: client.transaction_builder.send_transaction(TO, 1.0, ADDRESS))
signed = step("sign (local)", lambda: chain.sign(transfer))
step("broadcast", lambda: chain.broadcast(signed))
step("send_transaction", lambda: chain.send_transaction(TO, 1.0))
step("online_sign", lambda: chain.online_sign(client.transaction_builder.send_transaction(TO, 1.0, ADDRESS)))
finish()
