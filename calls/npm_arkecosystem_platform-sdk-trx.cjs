// Two compiled helpers need an install script, which we do not run: one has a JavaScript version, the other is not used here.
process.env.NODE_BACKEND = 'js';
const Module = require('node:module');
const load = Module._load;
Module._load = (name, ...rest) => (name.endsWith('keytar.node') ? {} : load(name, ...rest));
const { PHRASE, ADDRESS, TO, step, finish } = require('./lib.cjs');

(async () => {
  const { TRX } = await step('load', () => require(process.env.PACKAGE));
  const { Coins } = require('@arkecosystem/platform-sdk');
  const http = {
    get: async (url, query) => reply(await fetch(`${url}?${new URLSearchParams(query)}`)),
    post: async (url, body) => reply(await fetch(url, { method: 'POST', body: JSON.stringify(body) })),
  };
  const reply = async response => { const text = await response.text(); return { body: () => text, json: () => JSON.parse(text), status: () => response.status }; };
  const coin = await step('make coin', async () => {
    const made = Coins.CoinFactory.make(TRX, {
      network: 'trx.testnet', httpClient: http,
    });
    await made.__construct();
    return made;
  });
  await step('address from phrase', () => coin.address().fromMnemonic(PHRASE));
  await step('private key from phrase', () => coin.privateKey().fromMnemonic(PHRASE));
  await step('key pair from phrase', () => coin.keyPair().fromMnemonic(PHRASE));
  const { Signatories } = require('@arkecosystem/platform-sdk');
  const signatory = () => new Signatories.Signatory(new Signatories.MnemonicSignatory({ signingKey: PHRASE, address: ADDRESS, publicKey: '', privateKey: '' }));
  await step('sign message', () => coin.message().sign({ message: 'test', signatory: signatory() }));
  await step('sign transfer', async () => {
    return coin.transaction().transfer({ signatory: signatory(), data: { to: TO, amount: '1' } });
  });
  finish();
})();
