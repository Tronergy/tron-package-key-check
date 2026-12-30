<?php
require __DIR__ . '/lib.php';

$driver = step('new TRON driver', fn () => new BlockchainSdk\Drivers\Tron\TronDriver(['rpc_nodes' => [NODE]]));
step('own address is right', fn () => same((new BlockchainSdk\Drivers\Tron\TronWalletGenerator)->privateKeyToAddress(KEY)));
step('generateWallet', fn () => $driver->generateWallet());
step('send TRX', fn () => $driver->sendTransaction(['private_key' => KEY, 'to' => TO, 'amount' => '1']));
step('send token', fn () => $driver->sendTransaction(['private_key' => KEY, 'to' => TO, 'amount' => '1', 'token_contract' => TO]));
