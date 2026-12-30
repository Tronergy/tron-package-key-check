const { KEY, PHRASE, ADDRESS, TO, TOKEN, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const library = await step('load', () => require(process.env.PACKAGE));
  await step('own address is right', async () => {
    const own = (await library.getAddressFromPrivateKey({ privateKey: KEY, network: 'tron' })).address;
    if (own !== ADDRESS) throw new Error(own);
  });
  await step('wallet from phrase', () => library.generateWalletFromMnemonic({ mnemonic: PHRASE, network: 'tron' }));
  const common = { recipientAddress: TO, amount: 1, network: 'tron', rpcUrl: NODE, privateKey: KEY };
  await step('transfer TRX', () => library.transfer(common));
  await step('transfer token', () => library.transfer({ ...common, tokenAddress: TOKEN }));
  finish();
})();
