const { KEY, ADDRESS, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const library = await step('load', () => require(process.env.PACKAGE));
  const pair = await step('new KeyPair({ prv })', () => new library.KeyPair({ prv: KEY }));
  await step('own address is right', () => { if (pair.getAddress() !== ADDRESS) throw new Error(pair.getAddress()); });
  await step('getKeys', () => pair.getKeys());
  await step('signMessage', () => (pair.signMessage ? pair.signMessage('test') : library.Utils.signString('74657374', KEY)));
  await step('build and sign a transfer', async () => {
    const answer = await fetch(`${NODE}/wallet/createtransaction`, { method: 'POST',
      body: JSON.stringify({ owner_address: '41c8599111f29c1e1e061265b4af93ea1f274ad78a', to_address: '41a614f803b6fd780986a42c78ec9c7f77e6ded13c', amount: 1000 }) });
    const factory = require(`${process.env.PACKAGE}/dist/src/lib/builder`).getBuilder('ttrx');
    const builder = factory.from(await answer.json());
    builder.sign({ key: KEY });
    const built = await builder.build();
    if (!built.toJson().signature?.length) throw new Error('no signature');
  });
  finish();
})();
