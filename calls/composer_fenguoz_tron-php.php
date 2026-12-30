<?php
require __DIR__ . '/lib.php';

$api = step('new client', fn () => new Tron\Api(new GuzzleHttp\Client(['base_uri' => NODE])));
$trx = step('new TRX', fn () => new Tron\TRX($api));
step('generateAddress', fn () => $trx->generateAddress());
step('privateKeyToAddress', fn () => $trx->privateKeyToAddress(KEY));
$own = new Tron\Address(ADDRESS, KEY, Tron\Support\Key::getBase58CheckAddress('41' . Tron\Support\Key::privateKeyToAddress(KEY)) === ADDRESS ? '41' . Tron\Support\Key::privateKeyToAddress(KEY) : '');
$to = new Tron\Address(TO, '', '41a614f803b6fd780986a42c78ec9c7f77e6ded13c');
step('transfer TRX', fn () => $trx->transfer($own, $to, 1));
$token = step('new TRC20', fn () => new Tron\TRC20($api, ['contract_address' => TO, 'decimals' => 6]));
step('transfer token', fn () => $token->transfer($own, $to, 1));
