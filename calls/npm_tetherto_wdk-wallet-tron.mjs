import lib from './lib.cjs';
const { KEY, PHRASE, ADDRESS, TO, TOKEN, NODE, step, finish } = lib;

const library = await step('load', () => import(process.env.PACKAGE));
const wallet = await step('new wallet from phrase', () => new library.default(PHRASE, { provider: NODE }));
const account = await step('getAccount', () => wallet.getAccount(0));
await step('own address is right', async () => { const own = await account.getAddress(); if (own !== ADDRESS) throw new Error(own); });
await step('sign message', () => account.sign('test'));
await step('send TRX', () => account.sendTransaction({ to: TO, value: 1000n }));
await step('send token', () => account.transfer({ token: TOKEN, recipient: TO, amount: 1n }));
await step('private key signer', async () => {
  const signers = library.PrivateKeySignerTron ? library : await import(`${process.env.PACKAGE}/signers`);
  const signer = new signers.PrivateKeySignerTron(KEY);
  await signer.getAddress();
  return signer.sign('test');
});
finish();
