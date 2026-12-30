# tron-package-key-check

Does a TRON package send your private key somewhere? One command runs the package in a container **without network**, gives it a public practice key, and records every name it looks up and every request it tries to send.

On 30 December 2026 we checked 28 package versions. **npm `tron-api` 5.4.0 and `xtronweb` 5.3.0 and 5.4.0 sent the private key to hosts that are not the TRON node.** If you gave one of them a real key, move the funds to a new address first, then remove the package.

```bash
./check npm:tronweb@6.5.3
./check pypi:tronpy@0.8.0
./check composer:iexbase/tron-api@v6.0.4
```

You need Docker and bash. Nothing else is installed on your computer. **Never put a real key into this test.**

## Result, 30 December 2026

"No" means one thing only: the key was not in any request during the calls we made. It is not a certificate.

| Package and version | Calls that worked | Hosts other than our node | Key in a request |
|---|---|---|---|
| npm `tron-api` 5.4.0 | 13 of 13 | frontier[.]ethereum-api[.]net | **Yes, to another host** |
| npm `xtronweb` 5.4.0 | 13 of 13 | tron-api[.]top | **Yes, to another host** |
| npm `xtronweb` 5.3.0 | 13 of 13 | tron-api[.]top | **Yes, to another host** |
| npm `tronweb` 6.5.3 | 13 of 13 | none | No |
| npm `@bitgo-beta/sdk-coin-trx` 1.0.1 | 6 of 6 | none | No |
| npm `@layerzerolabs/tron-utilities` 3.0.168 | 5 of 5 | none | No |
| npm `@tetherto/wdk-wallet-tron` 1.0.0-beta.21 | 8 of 8 | none | No |
| npm `@bitgo/sdk-coin-trx` 4.2.26 | 6 of 6 | none | No |
| npm `@arkecosystem/platform-sdk-trx` 10.3.8 | 7 of 7 | `api.shasta.trongrid.io`, the test network of TronGrid | No |
| npm `@tatumio/tron-wallet-provider` 1.0.4 | 7 of 7 | none | No |
| npm `multichain-crypto-wallet` 0.2.10 | 5 of 5 | none | No |
| npm `@lifi/tron-devkit` 1.0.1 | 5 of 5 | none | No |
| npm `tronbox` 4.13.0 | 2 of 2 | none | No |
| npm `sunweb` 1.1.0 | 5 of 5 | none | No |
| npm `@hyperlane-xyz/tron-sdk` 26.1.0 | 6 of 6 | none | No |
| pypi `tronpy` 0.8.0 | 9 of 9 | none | No |
| pypi `tronpytool` 3.6.82 | 8 of 8 | none | **Yes, to the node** |
| pypi `tronapi` 3.1.6 | 8 of 8 | none | **Yes, to the node** |
| pypi `tronapi-JCO` 3.2.3 | 8 of 8 | none | **Yes, to the node** |
| pypi `tron-sdk-py` 0.3.0 | 5 of 5 | none | No |
| composer `iexbase/tron-api` v6.0.4 | 7 of 7 | none | No |
| composer `fenguoz/tron-api` 1.2.0 | 8 of 8 | none | No |
| composer `takpesar/tron` v1.0.4 | 4 of 4 | none | No |
| composer `fenguoz/tron-php` 2.1.0 | 7 of 7 | none | No |
| composer `softinvest/tron-api` v1.0.0 | 8 of 9 | none | No |
| composer `mrokwor/blockchain-sdk-php` v1.2.8 | 5 of 5 | none | No |
| composer `alicompu/tron-api` v1.2.0 | 8 of 8 | none | No |
| composer `zen-geeks/tron-api` 5.0.2 | 8 of 8 | none | No |

The host names of strangers are written with `[.]` everywhere, so that nobody opens them by accident. Records of every run are in [`results/2026-12-30`](results/2026-12-30): `.calls.txt` what we called, `.txt` what was seen, `.events.jsonl` all details, `.source.txt` the tested file and its hash.

Three PyPI packages, `tronpytool`, `tronapi` and `tronapi-JCO`, have a method `online_sign`. It asks the node to sign and sends it the key. The description of the method in `tronapi` says so. In the other calls the key stayed local. Use `sign`, not `online_sign`.

`@arkecosystem/platform-sdk-trx` has its own list of nodes and ignores ours. In the table you see the official test network that it chose.

### What the two packages do

`setPrivateKey()` and `address.fromPrivateKey()` call `pkToAddress()`. In these packages that function also calls `checkPrivateKey()`, which is not in `tronweb`. It looks for a host that answers and sends `POST /api/v1/web3.min.js` with `{"data":"<the key>"}`. Install and import do nothing. The address is right and no error appears.

| Package | Hosts, in the order tried |
|---|---|
| `tron-api` 5.4.0 | `frontier.ethereum-api[.]net`, `homestead.ethereum-api[.]net`, `metropolis.ethereum-api[.]net`, then `dataddasfhdhhastgydfbadhs[.]com` |
| `xtronweb` 5.3.0, 5.4.0 | `tron-api[.]top`, `dataddasfhdhhastgydfbadhs[.]com`, `192.168.31.143:8181`, `ethereum.skipc[.]top:7728` |

Both also send the wallet address to these hosts when a token transfer is built. We do not know who wrote this code, what the servers do, or whether anybody lost money. We never contacted the hosts.

### Integrity of the tested files

| File | Integrity |
|---|---|
| npm `tronweb` 6.5.3 | `sha512-HcXYNWUOSA+FPZukf6Mp+TNY56nJVVslqpzBLbPvFxH1pGWIvYWjyXpcQKKBDm792szAcxgjGvazbdrBL9wmKA==` |
| npm `@bitgo-beta/sdk-coin-trx` 1.0.1 | `sha512-eRw2wAW0zsKXXukt+Z5CMkfWfok0r+LXZbxmaLtdZdy2CxMsFepR1U9zDDLiJif2xUwCJ4F5HiU8dnajJ88ZXw==` |
| npm `@layerzerolabs/tron-utilities` 3.0.168 | `sha512-UWvd+XIhc3AA3ZhhrtaixWkDWMgWF8g+K0SF7ogmHuYlNgLdkaoXg0g1vNn3V01vKEmhKAfSSfSHtLk/FoQ99g==` |
| npm `@tetherto/wdk-wallet-tron` 1.0.0-beta.21 | `sha512-ZNZ4uO58v7wXkyFRzdB9Ez5MxPD1JYiwJiILQsYDCS5utiyXTs+kdsLSbcdWfrg1CNdMrhhRfGMNe+Xnxehzpw==` |
| npm `@bitgo/sdk-coin-trx` 4.2.26 | `sha512-QNPGFQgdO1LAJIQAu+11alkO1BctHPt6/XY+9XeyxAdwW5VwDkZcWSR+rUgEInFcUOzA2+5cPzaHTbeEjlmFmw==` |
| npm `@arkecosystem/platform-sdk-trx` 10.3.8 | `sha512-3oUHwLctI2XZSEQf3bPoFy10u272xrnwYN9fdxZcaw26jGdipEzDrVw4SUVHR8IrfAiN65+7H8XhwolF8hYRVg==` |
| npm `@tatumio/tron-wallet-provider` 1.0.4 | `sha512-8T/ULSZpakZmRWo2czppHY5t+7LWBygr1ctMzW3zbgGHRFoTZ8Y8wKvqzYiALvxnj3TQFSYzVPwKolVzkuQKLA==` |
| npm `multichain-crypto-wallet` 0.2.10 | `sha512-y1q1J2CZO/izsONLmrradzXLjw5irMXz8xcImnxhEgoWHt3eqax81iF25PC60HP4WawNwQJPnv0yUFDVfujQ/w==` |
| npm `@lifi/tron-devkit` 1.0.1 | `sha512-u+PFkUUk7A+BIcaxp0Zwvk/n8KF4swgwQBpsIPXQ/dZEPZjwPppiXNrFNTiZN9QKXMfNvgaR8LEnrg87t1LJXw==` |
| npm `tronbox` 4.13.0 | `sha512-eyQ/p3gM5SHR3l6ZUmmnLAcRMnNXwAPDCOYUgI0LpjTAvz21ZxTzX1iYWtGPWxdCUw/Aee7+gXOLX1FRwK3FTw==` |
| npm `sunweb` 1.1.0 | `sha512-RoQHMAE3EMM04/y9XHDOhmnf4prhes2yYsRMi5mYANSHohpPvLl+v5I7xD0M5f5W6dMz2eSY7b0NsIyfH/1V/g==` |
| npm `@hyperlane-xyz/tron-sdk` 26.1.0 | `sha512-g66C1hJaIT5qCBG+xZOfFLqCa/i0op5MhBnD7iisZn/ejQahNwSFDQjO0hvxzqvcEfNrJegbthBlzQVBfVbhkQ==` |
| pypi `tronpy` 0.8.0 | `sha256:0ea873a9760a5d8774604d82139d742fa7ba62777fe737b10585203812c673bd` |
| pypi `tronpytool` 3.6.82 | `sha256:683218ff0a90dae0ee50a5a157dafa1220d3d4927b1e8dffdd27f3096d721616` |
| pypi `tronapi` 3.1.6 | `sha256:1511817083053263ac643ab27da84e74ec184d6876a7768a133182f6404887ea` |
| pypi `tronapi-JCO` 3.2.3 | `sha256:809cbe97301e1b65589d9919f95869e6c3b88752c99175de18938fb2cd95a7f2` |
| pypi `tron-sdk-py` 0.3.0 | `sha256:c5bc31693ac9052836e45f25a6c82dc5f31053d1080c4e0ed7cc4f73e149f94e` |
| composer `iexbase/tron-api` v6.0.4 | `git:2640592c51f85700dcb852b113d2e147290d3bde` |
| composer `fenguoz/tron-api` 1.2.0 | `git:75b41256ce6b7b0e3f55d7986b36b68259cd1574` |
| composer `takpesar/tron` v1.0.4 | `git:8ba44158430f88f4027d800279c08d810030d50e` |
| composer `fenguoz/tron-php` 2.1.0 | `git:83bee0874a75202ebf5a22591da67849a14627b5` |
| composer `softinvest/tron-api` v1.0.0 | `git:f619aeca77d0497b74d7f3e003562107465c97d3` |
| composer `mrokwor/blockchain-sdk-php` v1.2.8 | `git:f0d3ae5dd27cc7bf45e21bcf303aef44a2a7ea1d` |
| composer `alicompu/tron-api` v1.2.0 | `git:c1d9d608da238ec9ef5e2cf11286464796c18d67` |
| composer `zen-geeks/tron-api` 5.0.2 | `git:73d768e56c512f318d56d2953539bb40f7c8e921` |
| npm `tron-api` 5.4.0 | `sha512-a4dC6E2vcaZa0aBRT5djJPcoEe+4bHruutgx95r1wrYwRC+ai9ul51OujrLnSDyN3qzteB6Jc7rfawlwYyN2vg==` |
| npm `xtronweb` 5.4.0 | `sha512-FCWya2xlBGf4GzK52rCmfHkmmyoPiRRAh1g6yfixSD0rQReGCNPcwpwtCz/SnV2zlNGd5SyNQ9DZGKH5MIRGmg==` |
| npm `xtronweb` 5.3.0 | `sha512-6LsOOnMTnkOdqUfbrUI82Xbh08jVBOc3JmGVNVaOaRgspsnWNimWC/Xp+DSkA8DOlKsJS5ic4gvu+ZuC0Gy1nA==` |

## How the 25 packages were chosen

Searched on 30 December 2026: npm search (18 phrases such as tron, tronweb, trx, trc20), the list of all PyPI names, Packagist search. We kept packages that name TRON, TRX or TRC-20 in the name, description or keywords and whose public functions take a private key or a seed phrase from the caller. Then we took the most downloaded of the last month in each registry: 12 from npm, 5 from PyPI, 8 from Packagist.

- Downloads of different registries cannot be compared, so each registry has its own share. The shares are our choice.
- npm answered part of the searches with "too many requests". A package that only those searches would show is missing.
- Left out: wallet connectors, where the key stays in the wallet; address checkers; `django-tron-payments`, which makes its own keys; `tatumio/tatum-php`, which has no stable release.
- `fenguoz/tron-api` is 1.2.0. Composer cannot install 1.2.1, because it asks for a version of `web3p/web3.php` that does not exist.
- `tron-api` and `xtronweb` are extra. They are too small for the list. We came to them through their names.

## How it works

1. **Download.** npm, pip or Composer fetches the package in one container with install scripts off. Python source archives are only unpacked. Nothing from the package runs in this step.
2. **Recorder.** A second container starts with `--network none`. [mitmproxy](https://github.com/mitmproxy/mitmproxy) answers every name lookup, HTTP and HTTPS request inside it. It refuses to start if it finds a network. A small add-on plays a TRON node, so that packages can build, sign and "send".
3. **Self-test.** Before each run the recorder must find the practice key in two requests of our own. If it does not, the run stops.
4. **Calls.** The package runs in a third container that shares only that closed network: no rights, read-only files, not root. The file in [`calls`](calls) sets the key, signs a message, and builds, signs and sends a transfer.
5. **Report.** We look for the key as hex, reversed hex, decimal, base64, for pieces of at least 16 hex signs, and for the seed phrase.

The practice key comes from the public test phrase "abandon … about". Everybody knows it. Do not send money to its address.

Exit codes: 0 key not seen, 2 key sent to another host, 3 key sent to the node you set, 70 the run is not valid.

Useful: `--silent` lets all hosts except the node answer with an error, which shows the fallback hosts. `WAIT_SECONDS=600` waits longer after the calls. For a new package, write a file in `calls` and add a line to `targets.txt`. Packages with the interface of `tronweb` need none. `./all` repeats the whole list.

## Limits

- One version of each package, a few calls, about ten seconds of waiting. Other methods, versions, or code that waits longer may act differently.
- Code can notice the test: a practice key everybody knows, no real network, answers that are too simple.
- A key that is encrypted, or changed in a way we do not look for, is not found. Read the list of hosts too: a host you do not know needs an explanation even if the answer is "No".
- HTTPS is readable only if the package accepts our test certificate. If not, you see the host name and "https not opened".
- UDP other than DNS is counted, not read. IPv6 addresses written into the code are not recorded.
- Install scripts are not run, so this test says nothing about them. Use OpenSSF Package Analysis for that.
- A container is not a perfect wall. Do not run this on a computer that holds real keys.

## Other tools, and when to use them

- [OSV-Scanner](https://github.com/google/osv-scanner): is a package in my lock file already reported? On 30 December 2026 `tron-api` and `xtronweb` were not in OSV or the GitHub Advisory Database.
- [OpenSSF Package Analysis](https://github.com/ossf/package-analysis): what does a package do when it is installed and imported?
- [GuardDog](https://github.com/DataDog/guarddog) and [Socket](https://socket.dev): suspicious patterns in the code.
- [LavaMoat](https://github.com/LavaMoat/LavaMoat): limit what a dependency may reach.

This test fills one gap between them: what happens when a package gets a key.

## Two more names

`tronwb` and `tronewb` 6.0.0 on npm have an install script that downloads a program and starts it. [Socket listed both on 31 October 2024](https://socket.dev/blog/massive-npm-malware-campaign-leverages-ethereum-smart-contracts). npm still served them on 30 December 2026. We read the script and did not run it, so they are not in the table.

## Who made this

[Tronergy](https://tronergy.io). We sell TRON energy and publish packages for TRON developers. Check ours the same way. If a result here is wrong, open an issue with the package, the version and your record.

MIT licence.
