// For tronweb and packages with the same interface.
const { KEY, PHRASE, ADDRESS, TO, TOKEN, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const library = await step('load', () => require(process.env.PACKAGE));
  const TronWeb = library?.TronWeb ?? library?.default?.TronWeb ?? library?.default ?? library;
  const client = await step('new client', () => new TronWeb({ fullHost: NODE }));
  if (!client) return finish();
  await step('setPrivateKey', () => client.setPrivateKey(KEY));
  await step('own address is right', () => { if (client.defaultAddress.base58 !== ADDRESS) throw new Error(client.defaultAddress.base58); });
  await step('address.fromPrivateKey', () => client.address.fromPrivateKey(KEY));
  if (TronWeb.fromMnemonic) await step('fromMnemonic', () => TronWeb.fromMnemonic(PHRASE));
  await step('createAccount', () => client.createAccount());
  if (client.trx.signMessageV2) await step('signMessageV2', () => client.trx.signMessageV2('test', KEY));
  await step('sign message (old)', () => client.trx.sign(Buffer.from('test').toString('hex')));
  const transfer = await step('build TRX transfer', () => client.transactionBuilder.sendTrx(TO, 1000, ADDRESS));
  const signed = transfer && await step('sign TRX transfer', () => client.trx.sign(transfer, KEY));
  if (signed) await step('send TRX transfer', () => client.trx.sendRawTransaction(signed));
  await step('build and sign token transfer', async () => {
    const built = await client.transactionBuilder.triggerSmartContract(TOKEN, 'transfer(address,uint256)', { feeLimit: 1e8 },
      [{ type: 'address', value: TO }, { type: 'uint256', value: 1 }], ADDRESS);
    return client.trx.sign(built.transaction, KEY);
  });
  finish();
})();
