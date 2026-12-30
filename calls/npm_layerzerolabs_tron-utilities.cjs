const { KEY, ADDRESS, TOKEN, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const library = await step('load', () => require(process.env.PACKAGE));
  const signer = { rpcSetting: NODE, privateKey: KEY };
  const client = await step('createTronWeb', () => library.createTronWeb(signer));
  await step('own address is right', () => { if (client.defaultAddress.base58 !== ADDRESS) throw new Error(client.defaultAddress.base58); });
  const call = { to: TOKEN, data: 'a9059cbb' + '00'.repeat(64), gasLimit: 100000, gasPrice: 100 };
  await step('signTronTx', () => library.signTronTx(call, signer));
  await step('signAndSendTronTransaction', () => library.signAndSendTronTransaction(call, signer));
  finish();
})();
