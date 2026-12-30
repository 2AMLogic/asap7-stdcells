# Regression record 20261229T231219Z-klt0.10.0

- overall: **PASS**
- klt: `0.10.0`, klayout: `0.30.14`
- PDK: lambdapdk v0.2.17 (ASAP7 PDK Release 1p7 (DRM asap7_drm_201207a.pdf), as shipped by lambdapdk v0.2.17)
- PDK file sha256: `{"gds":"75a7f40e6fa06fcb3d38c4e4a14db2ab715dc6bf382c58e9252ed5f4526777a6","cdl":"3e3e2548fb8f571c2e373dcbf565ecb0288e6433e803fbf06561cb16b70caf53"}`
- DRC deck: `<klt-install>/klayout_tools/decks/asap7.drc`, 272 rule categories
- DRC deck content hash (from the envelope): `sha256:82a03bffe81e6335038cf687333983dde090d4c262f72bc64d4dde7345dddd9f`
- Predictive-PDK layout/DRC/LVS tool results only. Not fabricated, not measured.

Coverage columns are quoted verbatim from each klt DRC envelope (`coverage.*`).

| cell | DRC | LVS | power_connectivity.status | LVS category_counts | layers_in_stream_without_rules | rules_skipped | deck_scope |
|---|---|---|---|---|---|---|---|
| INVx1_ASAP7_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"net.supply_fragmented":1,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND2x1_ASAP7_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"net.supply_fragmented":1,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR2x1_ASAP7_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"net.supply_fragmented":1,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| DFFHQNx1_ASAP7_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"net.supply_fragmented":1,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| TAPCELL_ASAP7_75t_R | PASS | n/a | n/a | n/a | [] | [] | [] |
| FILLERxp5_ASAP7_75t_R | FAIL standalone / PASS abutted | n/a | n/a | n/a | [] | [] | [] |
| INVx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| BUFx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| AND2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| OR2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| AOI21x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| OAI21x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND3x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR3x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| AOI22x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| OAI22x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| TIEHIx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| TIELOx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| XOR2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| XNOR2x1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| DHLx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| DFFHQNx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| INVx2_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| INVx4_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| BUFx2_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| BUFx4_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND2x2_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR2x2_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| SDFHQNx1_A7S_75t_R | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| FILLER1_A7S_75t_R | FAIL standalone / PASS abutted | n/a | n/a | n/a | [] | [] | [] |
| FILLER2_A7S_75t_R | PASS | n/a | n/a | n/a | [] | [] | [] |
| FILLER4_A7S_75t_R | PASS | n/a | n/a | n/a | [] | [] | [] |
| TAP_A7S_75t_R | PASS | n/a | n/a | n/a | [] | [] | [] |
| INVx1_A7S_75t_LVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| INVx1_A7S_75t_SLVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND2x1_A7S_75t_LVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NAND2x1_A7S_75t_SLVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR2x1_A7S_75t_LVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| NOR2x1_A7S_75t_SLVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| DFFHQNx1_A7S_75t_LVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| DFFHQNx1_A7S_75t_SLVT | PASS | PASS | "unchecked" | {"device.finfet_bulk_tied":2,"topology.top_level_pins_anchored":1} | [] | [] | [] |
| TAP_A7S_75t_LVT | PASS | n/a | n/a | n/a | [] | [] | [] |
| TAP_A7S_75t_SLVT | PASS | n/a | n/a | n/a | [] | [] | [] |

## Drawn cells

| cell | reproducible (script re-run, sha256 of GDS) | gds sha256 | cdl sha256 | script sha256 |
|---|---|---|---|---|
| INVx1_A7S_75t_R | PASS | `be3a49ca6bd1bed2bbfb1c764f0c132a21296fa60dd620e3fd38dbe4217149dd` | `7f04577a450b9197cf2f1a639f5b480a23130693d7704ddc47f171f1a1a00fa7` | `8718423b9e1aa723d67bdfa0eeb631072f4e74266f7d719dd9cac3559ffdf168` |
| BUFx1_A7S_75t_R | PASS | `444555a2953ab1ba89c52c4821ea1276d1bb7ab86c67826e6d47977d3152a57c` | `44d6c5874ed69c18c1d1df77541ddd4abc2fc7068c3df3ad19a10c75c391e308` | `06f124f48377428c542be07ca981634dc912e088bcd8009b6978ce4759a641c6` |
| NAND2x1_A7S_75t_R | PASS | `ca225773ada0018220aafb6c433194ea111e2e1e0ba37a26eccd2f5c979dcf37` | `d6741c767fd57879f0ba0f15adae920795d94c1f94a487f1ad7b7673af07151c` | `d04c6047434619ffa528a3418cb7e6bc8d4dad09626d29127e4c7863a0fd0eb9` |
| NOR2x1_A7S_75t_R | PASS | `2479a6e3e93b8b9b28656b5461bae1303913bb4c7b32c6dbc100e1fe67984476` | `3446e0767e29458055653788cc51c8f15d262bf662bc764760fce42518df36c5` | `76825dabe938c170d4c38fff9ba9fbde7b82491e0e3f3b3f803cba35a76784e9` |
| AND2x1_A7S_75t_R | PASS | `980f1b52b1f6be933f8e0d079adc93c5ebcd3b897b83e6bc50d6b9534163c700` | `c29e9c0418c3ea9a1514d8a5f8abcd662d8adda46b468b0ce8cae7fd910bdebc` | `1889b9474f057c793b51d8467acacc5b2ecfe200b6f15d79d568dfabc58a6737` |
| OR2x1_A7S_75t_R | PASS | `2f99fc7ce6a28446aeebfdba6f6c9f341da95701e3d971511ce85218fad39835` | `e3ac2a19c3587288db6387ba04d8a191e42ecd9ecdfae2852f68599d5f40e056` | `5081be052220c7ed5a26e60e59b9fc5cb10627bbce0efd8f28618e55095eccb7` |
| AOI21x1_A7S_75t_R | PASS | `14c3a9d5e5863d0b0be4b8330a178c41f950feeb566e75a7f43af4fe5c2e7c0e` | `ee48104737393c1c05940eba8b44ad187b3b2562f55b99844fc1538af8bc2644` | `5ee63f2fe4da665ed946bfce78287e07f109c49b03f6ed5a4c5fde6d3c672a9b` |
| OAI21x1_A7S_75t_R | PASS | `3025891fcea5ba53006a0e73adf1ced74f7ab05e20cbd9fe50555d648002eafc` | `81778ccb8638c57b212afb88b4bfc0d42ad616b5e1328fc1a65c2b410b7dcbbf` | `2c7ec939dc6f05ede124f689fdf04bf7cda9501a9fa7a68df8b75607e1f2576f` |
| NAND3x1_A7S_75t_R | PASS | `4e234bfe8632f1846730b260f4427afafe3a8becb79f752d85802ac0aabbac63` | `252eb323cf45942e76a021861da5773c9a9bb8e06bc58f0c40bc2740794b5814` | `f75ba00b57be522c8fd4101e7dc0ee9527eb67e9153c3a0aa94425a524a330eb` |
| NOR3x1_A7S_75t_R | PASS | `ed4fd6acf8eb30f141519ec0b03176e34c069fe3092d7dceeba6461950cbdbae` | `887521358d2dbfce1b48e6c856e5bf65468be72a4b2cfe8351e3da752db0f660` | `199139638a8664ebcba3bc489fc23abfd078c7ddfe47e9ab78fbc4bf395c6441` |
| AOI22x1_A7S_75t_R | PASS | `9e1f48a4332104c04f6973d387f4460edefd1fce7e420ac75bb566d6609ddb9d` | `00078a7f7e91045b748902202138adfc59c28c9c674ba186e910901a44aa66f4` | `4452fb358cda25ba8223635d8412de521a6602120832e4516fff21a02b34a0b0` |
| OAI22x1_A7S_75t_R | PASS | `e7697b823a1c28ff1d42f19cfc11761aa398405cf8390d6a51adcc3bb1bad155` | `ea77fb56ae7ccb1f334e72c0e3703f44d233f3d14536e4c5d1ba4b7fc20e38fb` | `4975287ce50bff1c1bb936becfdf5089cc6dc8ec90d5714c029e36d56500056e` |
| TIEHIx1_A7S_75t_R | PASS | `90b631717968a96fa5a19b55a856f7a54888ea79e0ae345b7970c08df516dba7` | `bbefc3cb943d5e928d3e6c2655d5d0c8ec78bec6523d958572ef463fd69bfc45` | `63e99c269fa7119c15b28db20f5b61969c9e385a00dee3a7193aea708ff51475` |
| TIELOx1_A7S_75t_R | PASS | `8aea407bb2ba6591f9edc3f62966646c50f97fdaaa287e16584329f62481c60b` | `b31af09267fe55917755444d61589f78144ebd0794fc0f2ed0f4ab7d384e4f9f` | `2db055c95176988bae4a1c997e2ea5cccaf2701ac733999c2115ffd009fd06bb` |
| XOR2x1_A7S_75t_R | PASS | `2f993a86c7fc67ed58be9324a128a1d22e10f96a668542f24fcf3e7560da8491` | `d8189dec20f0bf7baa0cbafacae2ce121d6ca1c721d6cf927660ae64745faa46` | `9ad28b409879b24e9d07e97d8eb3d7a174e84ad85a99f8d2bdaf496ac3dd9366` |
| XNOR2x1_A7S_75t_R | PASS | `291b6a49e9fab3bfae799bb056ecb71ca6c2c0adc28de449db6f18e130ed8976` | `8af9e840597cd051650f58035415414a875f1df35fe1cc4feed25c8b6b099218` | `98c4a92252330149e0b90f618e894260b3d84100a532527c76a558aa324e74d5` |
| DHLx1_A7S_75t_R | PASS | `723fd1a69122487a5e648636a4cb4dc67b63b25e6c580fdf11fae15ef2971759` | `7916f18b28164978f3714e731a6bf609c83ce1faedff454cd1ea7038221f1364` | `5ebd5f129ee4f6e4ecfee3f05a8662fd3e5f82f13f9ebd03279ebc4326248413` |
| DFFHQNx1_A7S_75t_R | PASS | `a4c841fa1a8383297d6af4fc7ae64a6935c39c108898a12e9f4fdbc72a9cf0d6` | `a9d8421bf25cb074303a90cb46e9a530f2ccde4df0ee410ca7597b8c6079ddb7` | `00c5d90551ab4aa05fc3c2f7b80eccdf5cee9fc8c78763263c40e6b2f3bdcb5a` |
| INVx2_A7S_75t_R | PASS | `4b49e4cc9c7a060fab91aefd25895a42c0bc2907afa6c0e2009295c6e1029bac` | `3b1e7c137630e557a2efdf2c564160b661e04ac1c3f26ff32e6a0e1a053d36f5` | `b1128498ed618cffc3a04f85b00be3e1973fe3a2407a450d5be0febc85765df1` |
| INVx4_A7S_75t_R | PASS | `f9ce8e93c7f7e3324cbe9c9a33574a108eb2cdec8d0fbef9bc85c56f1d89e581` | `667d62c47ef6ecf0585493eb8228443bbe762a3b5545be60644b6de4e5147866` | `e5c4af041a5bc77f1a458bdf54c98719f993dea4b3a48027c113142c15dd97fd` |
| BUFx2_A7S_75t_R | PASS | `842d755f8ada4949d01ae70cec9be658b8b856dbb9263297127898b09615a5bf` | `95559f7483a017d75d2d2ae3cff9d8c021a7887abae812b9d19fb8f0908e51d5` | `c5a6a6c3813936c12bba470205cc9af2d5b010c9dd6923b2327766056ba557d2` |
| BUFx4_A7S_75t_R | PASS | `b8c20a51195c8916c0c2b8ba2ef9d72e132ac8057cf1da8685da42eb973eaf89` | `a2ea58d330ba9a13ba1b4d58167cb1cf4e2a47daa5c8d2bb027892fe4d7199da` | `2c0dde21fae3b6e48de5ae95820cd40a63665ab71558f6b7ebdb5eadf04061bc` |
| NAND2x2_A7S_75t_R | PASS | `d6e8294aea31ddff714679929142dc4afb246fc2ac3e505dc931a927d065a38c` | `daedf8a27f1454aa9c0d6a83f7e54ac7e96e89570a63fa45d51da93c68ee5cb8` | `08719eb001bb3ea3303dfdfffc4b296435c446e46e653746a5616f824bfa96ba` |
| NOR2x2_A7S_75t_R | PASS | `36b946b4ef7ab2f40da84520d92d471cefad32b11cf843087d4d9ea5c937c54d` | `2e4de273c3be02a3bb8ba4deb1b40a785e6309a5f193ec02419699d34b868970` | `4026931498c55fd8cde57bb1c4d058f7d730803986824c42849e9a6a77a3991d` |
| SDFHQNx1_A7S_75t_R | PASS | `019ae0ed7e318d6e7617d3d3d63e4a03e8cdf6fbd270b4e6e7f29103fcfa1842` | `f50fdabb77daf2e6095a467a9fb627a2dada7f70a800b180629ba0929a2eaefa` | `a997bf0fcaab4ce2285c4d16c1b1aa56a85310811b294e46aadda0319d70b1ec` |
| FILLER1_A7S_75t_R | PASS | `b77b213c4a884faf770d382fed8c1af326467878f9d15428d61ad925d92cc729` | `n/a` | `1bac09db2786eae5f3dcb2221a5448fbf6a83577ab4004edf5a0e7cee2c64889` |
| FILLER2_A7S_75t_R | PASS | `c9513bc3890f1d24f2bf036ad4d5c7f0f3b03fb738129387d89ec6be397761dd` | `n/a` | `088f1bf20bacea37eb311394455bd840367de3d7d4eaf917e8324fd13a3495d4` |
| FILLER4_A7S_75t_R | PASS | `0b5455c4902ada06894dfc67f306e3a0e92143da87f22f44fa3ac706fbe01ea5` | `n/a` | `86f3274b6e4cd1ab2064197d02d954bb7a076431b1009c52e5bbbd9490a7771f` |
| TAP_A7S_75t_R | PASS | `e7023058369cd003f0df15850e7a254aa5a14e1c0eac6c67859a3d890648bd96` | `n/a` | `e7c61f3f5b6e3c5b646258bcd2fb5385fd773c42997a41c774ec5b968607cad1` |
| INVx1_A7S_75t_LVT | PASS | `3702730d0c595b6b9430129c750ce9d5d90cde02ce6ff0567e0156fb8001513f` | `f8392a06182559a6210ade7fb3e4391865182c4ace93208711795e2b1ca622a1` | `4e141fa7d63d6fe9666b21cc48a27cc9349718d1e884e861323af7edafa93992` |
| INVx1_A7S_75t_SLVT | PASS | `7e7034aae769f4df8d0e06b4f4b891c05b2ce796c9a4d997f6d3c9b4f28becc5` | `af1ca0b3d164283c32f8e7e7781693d5e0c0360d25c3765e3d46b15457bc21d5` | `3fcb5c67ce6c17ac4110949db8d3fd50fcb449252402cca11dbe2f0f90eea30a` |
| NAND2x1_A7S_75t_LVT | PASS | `49b86c44e16fba21558214a7b05dfdb7e53b4680a1d138ab514a3b16dccfc900` | `5b9bd37daee29471e3eb961bed2a866dbf4edd4a17d2651de9658b4469372c95` | `10a7ae5c20414bd7fed5615c14468726830b05b39fc0e43bbb2e081d4281934f` |
| NAND2x1_A7S_75t_SLVT | PASS | `d2e6541d3be8aa1c0ce9f4cb35221e99706f23c84ca7f604215e335b9d8e9d97` | `5e8216f062cd59023dab8f4166cb23e0f45fc743a0f916e22ed7974355112082` | `bb0218ba6f6be56017b864b2dd9d3a24f95e1199131164460de9453735127d7a` |
| NOR2x1_A7S_75t_LVT | PASS | `c5abf9cf5b6d9815f467c65432be0152c71fac777ff8b12b4886e5659d549cb5` | `343755b099b2f51b78936c44e7661936a0a94e0ac829066bde722590832b8dc7` | `c1c39a7560a3555272b46f6d69b7a14b451b98b398015e6313d17de938af7009` |
| NOR2x1_A7S_75t_SLVT | PASS | `0f9b3d409f1c4659b32d6577cee32fce942a85ece03e56aa4b6d13f81b7ba8b2` | `3ed4d70fe52476b367c2ad8e05bfe771020b77ac8b64d804b1b7a76fdf5ff03a` | `ac2f476f63e752dbdc31c15cf8892e3706993ffc19edaa3cc3c1c6e618294773` |
| DFFHQNx1_A7S_75t_LVT | PASS | `7a00fb15d390ce4b91db9117dab0dcbe774c0a932599db018530cf304403cca6` | `49428e49a5511ec6ce3c6c681b516ee9f3ea2ce39d4898d64418af60e366b513` | `904b3f64d24127e9e76dc8e0df246df0ec0c33b738131f5e4e20324735444440` |
| DFFHQNx1_A7S_75t_SLVT | PASS | `85bb0ed28ecdba2708123c114c5390c0b3ee8ecef69ab6dbab5cf7b9d9bfa869` | `7260358fd4b5a6a37cfef6cd68a88e4978fccff9a4c7b8fb5290b9cb6fc9159b` | `8b892150091beb158614c281a06c46642283f5ead3576c4e77ed97fb7ebed0a3` |
| TAP_A7S_75t_LVT | PASS | `df3824196865412ec4f86e12948ad7c62995a71c314593d993146dcc7d277748` | `n/a` | `39008ab746abcdd76997032a9799b2655c14878f8fd8e65fec1342326c5a362a` |
| TAP_A7S_75t_SLVT | PASS | `344e7d335dd2784fc7c533c4e0f84c079a070497c17ebf73f098594bf9f2cea9` | `n/a` | `5ea2c61b27819354b0337d59279548bca9d95026d97ffc7b70cfed98f209538d` |

### Abutment and grid cases (spec/stdcells.md, DRC acceptance 1, 3, 5)

| cell | case | kind | result | observed |
|---|---|---|---|---|
| FILLERxp5_ASAP7_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case1-self-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLERxp5_ASAP7_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| INVx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| INVx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| BUFx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| BUFx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NAND2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NAND2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NOR2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NOR2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AND2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| AND2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| AND2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OR2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| OR2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| OR2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI21x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| AOI21x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| AOI21x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI21x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| OAI21x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| OAI21x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND3x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NAND3x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NAND3x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR3x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NOR3x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NOR3x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| AOI22x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| AOI22x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| AOI22x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| OAI22x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| OAI22x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| OAI22x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIEHIx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| TIEHIx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| TIEHIx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TIELOx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| TIELOx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| TIELOx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XOR2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| XOR2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| XOR2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| XNOR2x1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| XNOR2x1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| XNOR2x1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DHLx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| DHLx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| DHLx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| DFFHQNx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| DFFHQNx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx2_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| INVx2_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| INVx2_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx4_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| INVx4_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| INVx4_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx2_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| BUFx2_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| BUFx2_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| BUFx4_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| BUFx4_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| BUFx4_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x2_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NAND2x2_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NAND2x2_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x2_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| NOR2x2_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| NOR2x2_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| SDFHQNx1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| SDFHQNx1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| SDFHQNx1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case1-self-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER1_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| FILLER1_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| FILLER1_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"violations","rule_counts":{"FIN.W.2":6,"GATE.S.3":2,"WELL.W.1":1}} |
| FILLER2_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER2_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| FILLER2_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| FILLER2_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| FILLER4_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| FILLER4_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| FILLER4_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_R | case2-pairs | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["INVx1_A7S_75t_R","BUFx1_A7S_75t_R","NAND2x1_A7S_75t_R","NOR2x1_A7S_75t_R","AND2x1_A7S_75t_R","OR2x1_A7S_75t_R","AOI21x1_A7S_75t_R","OAI21x1_A7S_75t_R","NAND3x1_A7S_75t_R","NOR3x1_A7S_75t_R","AOI22x1_A7S_75t_R","OAI22x1_A7S_75t_R","TIEHIx1_A7S_75t_R","TIELOx1_A7S_75t_R","XOR2x1_A7S_75t_R","XNOR2x1_A7S_75t_R","DHLx1_A7S_75t_R","DFFHQNx1_A7S_75t_R","INVx2_A7S_75t_R","INVx4_A7S_75t_R","BUFx2_A7S_75t_R","BUFx4_A7S_75t_R","NAND2x2_A7S_75t_R","NOR2x2_A7S_75t_R","SDFHQNx1_A7S_75t_R","FILLER1_A7S_75t_R","FILLER2_A7S_75t_R","FILLER4_A7S_75t_R","TAP_A7S_75t_R"]} |
| TAP_A7S_75t_R | case4-ends | drc_abutment | PASS | {"status":"clean","rule_counts":{},"rows":["tap-both","tap-left","tap-right"]} |
| TAP_A7S_75t_R | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_LVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| INVx1_A7S_75t_SLVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_LVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NAND2x1_A7S_75t_SLVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_LVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| NOR2x1_A7S_75t_SLVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_LVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| DFFHQNx1_A7S_75t_SLVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_LVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case1-row | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R0-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R0-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R0-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R0-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MX-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MX-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MX-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MX-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MY-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MY-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MY-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-MY-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R180-inv-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R180-inv-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R180-self-above | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case3-R180-self-below | drc_abutment | PASS | {"status":"clean","rule_counts":{}} |
| TAP_A7S_75t_SLVT | case5-grid | grid_check | PASS | {"status":"pass","failed":[],"drc_status":"clean","rule_counts":{}} |

## Merged test-layout stream (one `klt drc` request, cases 1-4 of every drawn cell)

- result: **PASS**; 1421 cases on 3306 rows, 29 cells; stream sha256 `8927641794146ae2501549d199e182199799d52f8b7e81c79e5166af6ef5ebc4`
- observed: `{"status":"clean","violation_count":0,"rule_counts":{},"coverage":{"layers_in_stream_without_rules":[],"rules_skipped":[],"deck_scope":[]}}`

## Negative-control coverage per rule family (spec/stdcells.md)

| family | rules fired by a caught control |
|---|---|
| WELL | `WELL.A.1A`, `WELL.A.1B`, `WELL.GATE.EX.1`, `WELL.GATE.EX.2`, `WELL.S.1`, `WELL.S.2`, `WELL.W.1`, `WELL.W.2` |
| FIN | `FIN.AUX.1`, `FIN.GRID.1`, `FIN.S.1`, `FIN.W.1`, `FIN.W.2` |
| GATE | `GATE.ACTIVE.AUX.3`, `GATE.ACTIVE.EX.1`, `GATE.ACTIVE.EX.2`, `GATE.ACTIVE.S.4`, `GATE.AUX.1`, `GATE.GRID.1`, `GATE.S.1`, `GATE.S.2`, `GATE.S.3`, `GATE.W.1`, `GATE.W.2` |
| ACTIVE | `ACTIVE.A.1A`, `ACTIVE.A.1B`, `ACTIVE.AUX.1`, `ACTIVE.FIN.EX.1`, `ACTIVE.S.1`, `ACTIVE.S.2A`, `ACTIVE.S.2B`, `ACTIVE.W.1`, `ACTIVE.W.2`, `ACTIVE.W.3`, `ACTIVE.WELL.EN.1`, `ACTIVE.WELL.S.4` |
| GCUT | `GCUT.ACTIVE.S.1`, `GCUT.AUX.1`, `GCUT.AUX.2`, `GCUT.AUX.3`, `GCUT.GATE.EX.1`, `GCUT.GATE.S.2`, `GCUT.S.3`, `GCUT.W.1` |
| NSELECT | `NSELECT.ACTIVE.EN.1`, `NSELECT.ACTIVE.EN.2`, `NSELECT.GATE.EX.1`, `NSELECT.GATE.EX.2`, `NSELECT.PSELECT.AUX.1`, `NSELECT.W.1`, `NSELECT.W.2` |
| PSELECT | `PSELECT.ACTIVE.EN.1`, `PSELECT.ACTIVE.EN.2`, `PSELECT.GATE.EX.1`, `PSELECT.GATE.EX.2`, `PSELECT.W.1`, `PSELECT.W.2` |
| SLVT | `SLVT.ACTIVE.EN.1`, `SLVT.ACTIVE.EN.2`, `SLVT.GATE.EX.1`, `SLVT.GATE.EX.2`, `SLVT.W.1`, `SLVT.W.2` |
| LVT | `LVT.ACTIVE.EN.1`, `LVT.ACTIVE.EN.2`, `LVT.GATE.EX.1`, `LVT.GATE.EX.2`, `LVT.W.1`, `LVT.W.2` |
| SDT | `SDT.ACTIVE.AUX.2`, `SDT.ACTIVE.AUX.3`, `SDT.ACTIVE.OV.1`, `SDT.GATE.AUX.1`, `SDT.GATE.S.2`, `SDT.LISD.AUX.4`, `SDT.LISD.OV.2`, `SDT.S.1`, `SDT.W.1`, `SDT.W.2`, `SDT.W.3` |
| LISD | `LISD.A.1`, `LISD.S.1`, `LISD.S.2`, `LISD.S.3`, `LISD.W.1` |
| LIG | `LIG.A.1`, `LIG.GATE.A.3`, `LIG.GATE.AUX.1`, `LIG.GATE.EX.1`, `LIG.GATE.S.10`, `LIG.GATE.S.9A`, `LIG.GATE.S.9B`, `LIG.GCUT.S.11`, `LIG.LISD.A.2`, `LIG.LISD.OV.1`, `LIG.LISD.S.6`, `LIG.LISD.S.7`, `LIG.S.1`, `LIG.S.2`, `LIG.S.3`, `LIG.S.4`, `LIG.S.5`, `LIG.SDT.S.8`, `LIG.W.1` |
| V0 | `V0.AUX.1`, `V0.LIG.A.1`, `V0.M1.EN.1`, `V0.W.1` |
| M1 | `M1.A.1`, `M1.S.1`, `M1.S.2`, `M1.S.3`, `M1.S.4`, `M1.S.5`, `M1.S.6`, `M1.W.1` |
| M2 | `M2.A.1`, `M2.S.1`, `M2.S.2`, `M2.S.3`, `M2.S.4`, `M2.S.5`, `M2.S.6`, `M2.W.1` |
| M3 | `M3.A.1`, `M3.S.1`, `M3.S.2`, `M3.S.3`, `M3.S.4`, `M3.S.5`, `M3.S.6`, `M3.W.1` |
| V1 | `V1.AUX.1`, `V1.M1.EN.1`, `V1.M2.EN.2`, `V1.W.1` |
| V2 | `V2.AUX.1`, `V2.M2.EN.1`, `V2.M3.EN.2`, `V2.W.1` |
| V3 | `V3.AUX.1`, `V3.M3.EN.1`, `V3.M4.AUX.2`, `V3.M4.EN.2`, `V3.W.1` |

ABUTMENT VERDICT FILLERxp5_ASAP7_75t_R (decision 0007): the DRC verdict is its abutment cases; the standalone result is `FAIL` with rule counts `{"FIN.W.2":10,"GATE.S.3":2,"NSELECT.W.1":1,"PSELECT.W.1":1,"WELL.W.1":1}`, recorded in its drc.json.

ABUTMENT VERDICT FILLER1_A7S_75t_R (decision 0007): the DRC verdict is its abutment cases; the standalone result is `FAIL` with rule counts `{"FIN.W.2":6,"GATE.S.3":2,"WELL.W.1":1}`, recorded in its drc.json.

## NFIN of the kept `klt extract` netlist against the CDL (exact, per device class)

| cell | result | extract nfin | cdl nfin |
|---|---|---|---|
| INVx1_A7S_75t_R | PASS | {"nmos":[3],"pmos":[3]} | {"nmos":[3],"pmos":[3]} |
| BUFx1_A7S_75t_R | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| NAND2x1_A7S_75t_R | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| NOR2x1_A7S_75t_R | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| AND2x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| OR2x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| AOI21x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| OAI21x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| NAND3x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| NOR3x1_A7S_75t_R | PASS | {"nmos":[3,3,3],"pmos":[3,3,3]} | {"nmos":[3,3,3],"pmos":[3,3,3]} |
| AOI22x1_A7S_75t_R | PASS | {"nmos":[3,3,3,3],"pmos":[3,3,3,3]} | {"nmos":[3,3,3,3],"pmos":[3,3,3,3]} |
| OAI22x1_A7S_75t_R | PASS | {"nmos":[3,3,3,3],"pmos":[3,3,3,3]} | {"nmos":[3,3,3,3],"pmos":[3,3,3,3]} |
| TIEHIx1_A7S_75t_R | PASS | {"nmos":[],"pmos":[3]} | {"nmos":[],"pmos":[3]} |
| TIELOx1_A7S_75t_R | PASS | {"nmos":[3],"pmos":[]} | {"nmos":[3],"pmos":[]} |
| XOR2x1_A7S_75t_R | PASS | {"nmos":[3,3,3,3,3,3],"pmos":[3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3],"pmos":[3,3,3,3,3,3]} |
| XNOR2x1_A7S_75t_R | PASS | {"nmos":[3,3,3,3,3,3],"pmos":[3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3],"pmos":[3,3,3,3,3,3]} |
| DHLx1_A7S_75t_R | PASS | {"nmos":[3,3,3,3,3],"pmos":[3,3,3,3,3]} | {"nmos":[3,3,3,3,3],"pmos":[3,3,3,3,3]} |
| DFFHQNx1_A7S_75t_R | PASS | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} |
| INVx2_A7S_75t_R | PASS | {"nmos":[6],"pmos":[6]} | {"nmos":[6],"pmos":[6]} |
| INVx4_A7S_75t_R | PASS | {"nmos":[12],"pmos":[12]} | {"nmos":[12],"pmos":[12]} |
| BUFx2_A7S_75t_R | PASS | {"nmos":[3,6],"pmos":[3,6]} | {"nmos":[3,6],"pmos":[3,6]} |
| BUFx4_A7S_75t_R | PASS | {"nmos":[6,12],"pmos":[6,12]} | {"nmos":[6,12],"pmos":[6,12]} |
| NAND2x2_A7S_75t_R | PASS | {"nmos":[6,6],"pmos":[6,6]} | {"nmos":[6,6],"pmos":[6,6]} |
| NOR2x2_A7S_75t_R | PASS | {"nmos":[6,6],"pmos":[6,6]} | {"nmos":[6,6],"pmos":[6,6]} |
| SDFHQNx1_A7S_75t_R | PASS | {"nmos":[3,3,3,3,3,3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3,3,3,3,3,3]} |
| INVx1_A7S_75t_LVT | PASS | {"nmos":[3],"pmos":[3]} | {"nmos":[3],"pmos":[3]} |
| INVx1_A7S_75t_SLVT | PASS | {"nmos":[3],"pmos":[3]} | {"nmos":[3],"pmos":[3]} |
| NAND2x1_A7S_75t_LVT | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| NAND2x1_A7S_75t_SLVT | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| NOR2x1_A7S_75t_LVT | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| NOR2x1_A7S_75t_SLVT | PASS | {"nmos":[3,3],"pmos":[3,3]} | {"nmos":[3,3],"pmos":[3,3]} |
| DFFHQNx1_A7S_75t_LVT | PASS | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} |
| DFFHQNx1_A7S_75t_SLVT | PASS | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} | {"nmos":[3,3,3,3,3,3,3,3,3],"pmos":[3,3,3,3,3,3,3,3,3]} |

Threshold variants (issue #410) extract under exactly their marker's device classes, fin counts unchanged from the RVT cell (`nfin-reconcile`, `expected_classes`): INVx1_A7S_75t_LVT `nmos_lvt, pmos_lvt`; INVx1_A7S_75t_SLVT `nmos_slvt, pmos_slvt`; NAND2x1_A7S_75t_LVT `nmos_lvt, pmos_lvt`; NAND2x1_A7S_75t_SLVT `nmos_slvt, pmos_slvt`; NOR2x1_A7S_75t_LVT `nmos_lvt, pmos_lvt`; NOR2x1_A7S_75t_SLVT `nmos_slvt, pmos_slvt`; DFFHQNx1_A7S_75t_LVT `nmos_lvt, pmos_lvt`; DFFHQNx1_A7S_75t_SLVT `nmos_slvt, pmos_slvt`.

## Fill and tap structural check (zero extracted devices, expected layer set)

| cell | result | observed |
|---|---|---|
| FILLER1_A7S_75t_R | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","19/0","19/251","2/0","7/0"]} |
| FILLER2_A7S_75t_R | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","12/0","13/0","19/0","19/251","2/0","7/0"]} |
| FILLER4_A7S_75t_R | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","12/0","13/0","19/0","19/251","2/0","7/0"]} |
| TAP_A7S_75t_R | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","11/0","12/0","13/0","17/0","18/0","19/0","19/251","2/0","7/0","88/0"]} |
| TAP_A7S_75t_LVT | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","11/0","12/0","13/0","17/0","18/0","19/0","19/251","2/0","7/0","88/0","98/0"]} |
| TAP_A7S_75t_SLVT | PASS | {"device_count":0,"net_count":2,"layers":["1/0","10/0","100/0","11/0","12/0","13/0","17/0","18/0","19/0","19/251","2/0","7/0","88/0","97/0"]} |

## Library LVS (item 4 form: merged stream vs library CDL)

- result: **PASS** over 29 drawn cells, flattened on both sides
- observed: `{"status":"match","counts":{"nets":{"layout":132,"reference":132,"matched":132},"devices":{"layout":168,"reference":168,"matched":168},"pins":{"layout":2,"reference":2,"matched":2}},"category_counts":{"device.finfet_bulk_tied":48,"topology.flattened":2},"power_connectivity":"unchecked"}`
- stream and CDL sha256: `{"gds":"b7198782cea262ae1b1327a4f2dadc8606971589486078bccca8605c3cd321e7","cdl":"82ac1073ed223c6a050d2e23ac3e297acca6e4fb91525340f4e83b53bcd5956c"}`

## LEF view (regenerated from the GDS, then checked against it)

- result: **PASS**; regenerated byte-identically: `PASS`; `layout/A7S_75t_R.lef` sha256 `58f3dd44b150b02f34c08530a242c252ff065e9cd933be6c85c2ffee7387ccf9`
- cells checked: 39, failing: none

## Mixed-threshold rows (issue #410; one `klt drc` per row, markers from `klt_helper.py vt`)

Each row mixes RVT cells (no marker) with LVT (98/0) and SLVT (97/0) twins: a same-threshold seam is two markers that merge into one polygon, a different-threshold boundary is two that touch with zero shared area (VT.AUX.2). `markers` lists the merged polygons per layer, `overlaps` the area each pair shares, and `least_enclosure` how the merged marker boundaries meet the deck's enclosure rules, by the deck's own enclosing metric (`projection`) on the placed stream: the least enclosure of every ACTIVE the marker covers and the least extension past every gate it passes, sideways and at the ends.

| row | cells | result | observed |
|---|---|---|---|
| mixed-threshold-row | INVx1_A7S_75t_R, TAP_A7S_75t_LVT, INVx1_A7S_75t_LVT, INVx1_A7S_75t_LVT, INVx1_A7S_75t_SLVT, TAP_A7S_75t_SLVT, INVx1_A7S_75t_R | PASS | {"status":"clean","rule_counts":{},"markers":{"markers":{"97/0":[{"bbox_nm":[594,0,864,270],"area_nm2":72900,"is_box":true}],"98/0":[{"bbox_nm":[162,0,594,270],"area_nm2":116640,"is_box":true}]},"least_enclosure":{"97/0":{"active_covered":4,"gate_passed":9,"active_side_nm":46,"active_end_nm":27,"gate_side_nm":17,"gate_end_nm":18},"98/0":{"active_covered":6,"gate_passed":14,"active_side_nm":46,"active_end_nm":27,"gate_side_nm":17,"gate_end_nm":18}},"overlaps":[{"layers":["97/0","98/0"],"area_nm2":0}]}} |
- `mixed-threshold-row` 97/0 (SLVT), x 594..864 nm: 4 ACTIVE covered, 9 gates passed; least enclosure 46 nm (SLVT.ACTIVE.EN.1 needs 46); 27 nm (SLVT.ACTIVE.EN.2 needs 27); 17 nm (SLVT.GATE.EX.1 needs 7); 18 nm (SLVT.GATE.EX.2 needs 7); shared area 0 nm^2 with 98/0
- `mixed-threshold-row` 98/0 (LVT), x 162..594 nm: 6 ACTIVE covered, 14 gates passed; least enclosure 46 nm (LVT.ACTIVE.EN.1 needs 46); 27 nm (LVT.ACTIVE.EN.2 needs 27); 17 nm (LVT.GATE.EX.1 needs 7); 18 nm (LVT.GATE.EX.2 needs 7); shared area 0 nm^2 with 97/0

## Negative controls (must be CAUGHT)

| control | base cell | result | observed |
|---|---|---|---|
| drc-m1-spacing | INVx1_ASAP7_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.2":7,"M1.W.1":1}} |
| lvs-wrong-nfin | INVx1_ASAP7_75t_R | CAUGHT | {"status":"mismatch","category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"net.supply_fragmented":1,"topology":1,"topology.top_level_pins_anchored":1}} |
| filler-abutted-fin-width | FILLERxp5_ASAP7_75t_R | CAUGHT | {"status":"violations","rule_counts":{"FIN.S.1":2,"FIN.W.1":1}} |
| drawn-m1-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.1":1}} |
| drawn-fin-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"FIN.S.1":1,"FIN.W.1":1}} |
| drawn-gate-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.S.1":1,"GATE.S.2":2,"GATE.W.1":1,"GATE.W.2":1,"GCUT.AUX.2":1,"LIG.GATE.S.9B":1}} |
| drawn-gcut-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GCUT.AUX.1":1,"GCUT.GATE.EX.1":1,"GCUT.GATE.S.2":1,"GCUT.W.1":1}} |
| drawn-active-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.A.1A":1,"ACTIVE.S.2B":1,"ACTIVE.W.3":1,"GATE.ACTIVE.S.4":1,"NSELECT.ACTIVE.EN.1":1}} |
| drawn-sdt-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.AUX.3":1,"SDT.GATE.AUX.1":1,"SDT.LISD.AUX.4":1,"SDT.S.1":1,"SDT.W.1":1}} |
| drawn-lisd-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LISD.S.1":1,"LISD.W.1":1}} |
| drawn-lig-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.A.1":1,"LIG.GATE.AUX.1":1,"LIG.GATE.S.9A":2,"LIG.W.1":1}} |
| drawn-v0-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V0.AUX.1":2,"V0.W.1":2}} |
| drawn-m1-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.1":1,"M1.W.1":1}} |
| drawn-m1-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.A.1":1,"M1.S.2":1}} |
| drawn-active-height | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.A.1A":1,"ACTIVE.AUX.1":1,"ACTIVE.W.1":1,"ACTIVE.W.2":1,"ACTIVE.WELL.EN.1":1,"GATE.ACTIVE.AUX.3":1,"GATE.ACTIVE.EX.2":2,"GCUT.AUX.3":1}} |
| drawn-fin-length | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"FIN.W.2":1}} |
| drawn-well-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.WELL.EN.1":1,"WELL.W.1":1}} |
| drawn-nselect-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"NSELECT.PSELECT.AUX.1":1,"NSELECT.W.1":1}} |
| drawn-pselect-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"NSELECT.PSELECT.AUX.1":1,"PSELECT.W.1":1}} |
| drawn-slvt-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SLVT.W.1":1}} |
| drawn-lvt-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LVT.W.1":1}} |
| drawn-m2-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.W.1":1}} |
| drawn-m3-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.W.1":1}} |
| drawn-v1-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V1.AUX.1":1,"V1.W.1":2}} |
| drawn-v2-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V2.AUX.1":1,"V2.W.1":2}} |
| drawn-v3-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V3.AUX.1":1,"V3.W.1":2}} |
| drawn-v1-m1-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V1.AUX.1":1,"V1.M1.EN.1":2}} |
| drawn-active-fin-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.FIN.EX.1":1,"FIN.S.1":2}} |
| drawn-active-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.A.1A":1,"ACTIVE.S.1":1,"ACTIVE.W.1":1,"ACTIVE.W.2":1,"ACTIVE.WELL.EN.1":1,"GATE.ACTIVE.EX.2":2,"PSELECT.ACTIVE.EN.2":1}} |
| drawn-active-well-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.A.1A":1,"ACTIVE.S.1":1,"ACTIVE.W.1":1,"ACTIVE.W.2":1,"ACTIVE.WELL.S.4":1,"GATE.ACTIVE.EX.2":2,"NSELECT.ACTIVE.EN.2":1}} |
| drawn-active-hole | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.A.1A":1,"ACTIVE.A.1B":1,"ACTIVE.S.1":3,"ACTIVE.S.2B":1,"ACTIVE.W.1":3,"ACTIVE.W.2":1,"ACTIVE.W.3":2,"ACTIVE.WELL.S.4":4,"GATE.ACTIVE.AUX.3":1,"GATE.ACTIVE.EX.2":2,"NSELECT.ACTIVE.EN.2":2}} |
| drawn-active-sd-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.S.2A":1,"ACTIVE.S.2B":1,"GATE.ACTIVE.EX.2":2,"NSELECT.ACTIVE.EN.1":1}} |
| drawn-gate-active-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.W.2":1,"ACTIVE.WELL.EN.1":1,"GATE.ACTIVE.AUX.3":2,"GATE.ACTIVE.EX.1":1,"GATE.ACTIVE.EX.2":2,"PSELECT.ACTIVE.EN.2":1}} |
| drawn-fin-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"FIN.AUX.1":1,"FIN.S.1":2,"FIN.W.1":1,"FIN.W.2":1}} |
| drawn-gate-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.ACTIVE.AUX.3":1,"GATE.AUX.1":1,"GATE.S.1":1,"GATE.S.2":1,"GATE.W.1":1,"GATE.W.2":1,"SDT.GATE.AUX.1":1}} |
| drawn-gate-isolated | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.S.3":1,"GATE.W.2":1,"PSELECT.GATE.EX.2":1,"WELL.GATE.EX.2":1}} |
| drawn-gcut-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GCUT.S.3":1,"GCUT.W.1":1}} |
| drawn-gcut-channel-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.ACTIVE.EX.1":1,"GCUT.ACTIVE.S.1":1,"GCUT.AUX.2":2,"GCUT.GATE.EX.1":2,"GCUT.W.1":1}} |
| drawn-nselect-active-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.W.2":1,"NSELECT.ACTIVE.EN.2":1,"SDT.ACTIVE.AUX.2":2}} |
| drawn-pselect-active-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.W.2":1,"ACTIVE.WELL.EN.1":1,"PSELECT.ACTIVE.EN.2":1,"SDT.ACTIVE.AUX.2":2}} |
| drawn-pselect-gate-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"PSELECT.GATE.EX.2":1,"WELL.GATE.EX.2":1}} |
| drawn-well-gate-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"PSELECT.GATE.EX.2":1,"WELL.GATE.EX.2":1}} |
| drawn-m1-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.3":1}} |
| drawn-m1-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":1}} |
| drawn-m1-tip-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.5":1}} |
| drawn-m1-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.6":2}} |
| drawn-m2-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.A.1":1}} |
| drawn-m2-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.1":1}} |
| drawn-m2-tip-to-side | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.2":1}} |
| drawn-m2-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.3":1}} |
| drawn-m2-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.4":1}} |
| drawn-m2-tip-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.5":1}} |
| drawn-m2-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M2.S.6":2}} |
| drawn-m3-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.A.1":1}} |
| drawn-m3-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.1":1}} |
| drawn-m3-tip-to-side | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.2":1}} |
| drawn-m3-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.3":1}} |
| drawn-m3-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.4":1}} |
| drawn-m3-tip-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.5":1}} |
| drawn-m3-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M3.S.6":2}} |
| drawn-m4-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.1":2,"M4.W.1":1}} |
| drawn-m4-max-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.W.2":1}} |
| drawn-m4-width-step | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.W.3":1}} |
| drawn-m4-min-length | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.W.5":1}} |
| drawn-m4-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.1":4,"M4.AUX.2":2,"M4.S.1":1}} |
| drawn-m4-end-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.S.2":1}} |
| drawn-m4-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.1":4}} |
| drawn-m4-track | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.2":4}} |
| drawn-m4-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.3":1}} |
| drawn-v1-m2-endcap | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V1.M2.EN.2":1}} |
| drawn-v2-m2-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V2.M2.EN.1":1}} |
| drawn-v2-m3-endcap | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V2.M3.EN.2":1}} |
| drawn-v3-m3-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V3.M3.EN.1":1}} |
| drawn-v3-m4-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V3.M4.EN.2":1}} |
| drawn-v3-m4-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V3.M4.AUX.2":2}} |
| drawn-lig-side-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.S.1":1}} |
| drawn-lig-tip-to-side | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.S.2":1}} |
| drawn-lig-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.S.3":1}} |
| drawn-lig-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.S.4":1}} |
| drawn-lig-tip-narrow-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.S.5":1}} |
| drawn-lig-gate-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.GATE.S.10":1,"LIG.GATE.S.9B":2}} |
| drawn-lig-gcut-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.GATE.S.9B":1,"LIG.GCUT.S.11":1}} |
| drawn-lig-gate-overlap-edge | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.GATE.AUX.1":1,"LIG.GATE.EX.1":1,"LIG.LISD.S.6":2,"LIG.SDT.S.8":2}} |
| drawn-lig-gate-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.GATE.A.3":1,"LIG.GATE.AUX.1":1,"LIG.GATE.S.9B":1}} |
| drawn-lig-lisd-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.LISD.A.2":1}} |
| drawn-lig-lisd-overlap-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.LISD.OV.1":1}} |
| drawn-lig-lisd-net-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.LISD.S.6":1}} |
| drawn-lig-lisd-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.LISD.S.6":2,"LIG.LISD.S.7":2}} |
| drawn-lig-sdt-net-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LIG.SDT.S.8":1,"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.AUX.3":1,"SDT.LISD.AUX.4":1}} |
| drawn-lisd-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LISD.A.1":1}} |
| drawn-lisd-tip-to-side | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LISD.S.2":1}} |
| drawn-lisd-tip-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"LISD.S.3":1}} |
| drawn-nselect-height | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"NSELECT.W.2":1}} |
| drawn-pselect-height | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"PSELECT.W.2":1}} |
| drawn-nselect-gate-side-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.AUX.1":1,"GATE.W.1":1,"NSELECT.GATE.EX.1":1}} |
| drawn-pselect-gate-side-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.AUX.1":1,"GATE.W.1":1,"PSELECT.GATE.EX.1":1,"WELL.GATE.EX.1":1}} |
| drawn-nselect-gate-end-extension | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"NSELECT.GATE.EX.2":1}} |
| drawn-pselect-active-side-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"GATE.ACTIVE.AUX.3":1,"PSELECT.ACTIVE.EN.1":1}} |
| drawn-sdt-active-overlap | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"ACTIVE.AUX.1":1,"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.OV.1":1,"SDT.LISD.AUX.4":1}} |
| drawn-sdt-gate-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SDT.GATE.S.2":1,"SDT.LISD.AUX.4":1,"SDT.S.1":1}} |
| drawn-sdt-lisd-overlap | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.AUX.3":1,"SDT.LISD.AUX.4":1,"SDT.LISD.OV.2":1}} |
| drawn-sdt-height | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.AUX.3":1,"SDT.LISD.AUX.4":1,"SDT.W.2":1,"SDT.W.3":1}} |
| drawn-sdt-height-step | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"SDT.ACTIVE.AUX.2":2,"SDT.ACTIVE.AUX.3":1,"SDT.LISD.AUX.4":1,"SDT.W.3":1}} |
| drawn-v0-lig-overlap | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V0.LIG.A.1":1}} |
| drawn-v0-m1-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.A.1":1,"V0.M1.EN.1":1}} |
| drawn-invx2-m1-width | INVx2_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":2,"M1.W.1":1}} |
| drawn-invx4-m1-width | INVx4_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":2,"M1.W.1":1}} |
| drawn-bufx2-m1-width | BUFx2_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":2,"M1.W.1":1}} |
| drawn-bufx4-m1-width | BUFx4_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":2,"M1.W.1":1}} |
| drawn-nand2x2-m1-width | NAND2x2_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":1,"M1.S.5":1,"M1.W.1":1}} |
| drawn-nor2x2-m1-width | NOR2x2_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M1.S.4":1,"M1.S.5":1,"M1.W.1":1}} |
| drawn-lvs-wrong-nfin | INVx1_A7S_75t_R | CAUGHT | {"status":"mismatch","category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-INVx1 | INVx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-INVx1 | INVx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-INVx1 | INVx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-INVx1 | INVx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-BUFx1 | BUFx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-BUFx1 | BUFx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-BUFx1 | BUFx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-BUFx1 | BUFx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":4,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NAND2x1 | NAND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NAND2x1 | NAND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NAND2x1 | NAND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NAND2x1 | NAND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NOR2x1 | NOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NOR2x1 | NOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NOR2x1 | NOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NOR2x1 | NOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-AND2x1 | AND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":3,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-AND2x1 | AND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":3,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-AND2x1 | AND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":3,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-AND2x1 | AND2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-OR2x1 | OR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-OR2x1 | OR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-OR2x1 | OR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-OR2x1 | OR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-AOI21x1 | AOI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-AOI21x1 | AOI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-AOI21x1 | AOI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-AOI21x1 | AOI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A1","A2"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-OAI21x1 | OAI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-OAI21x1 | OAI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-OAI21x1 | OAI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-OAI21x1 | OAI21x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A1","A2"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NAND3x1 | NAND3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NAND3x1 | NAND3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NAND3x1 | NAND3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NAND3x1 | NAND3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NOR3x1 | NOR3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NOR3x1 | NOR3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NOR3x1 | NOR3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NOR3x1 | NOR3x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-AOI22x1 | AOI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-AOI22x1 | AOI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-AOI22x1 | AOI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-AOI22x1 | AOI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A1","A2"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-OAI22x1 | OAI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-OAI22x1 | OAI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-OAI22x1 | OAI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-OAI22x1 | OAI22x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A1","A2"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-TIEHIx1 | TIEHIx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":3,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-TIEHIx1 | TIEHIx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":3,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-TIEHIx1 | TIEHIx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":3,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-TIEHIx1 | TIEHIx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["H","VSS"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-TIELOx1 | TIELOx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-TIELOx1 | TIELOx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-TIELOx1 | TIELOx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-TIELOx1 | TIELOx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["L","VDD"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-XOR2x1 | XOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-XOR2x1 | XOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-XOR2x1 | XOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-XOR2x1 | XOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":6,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-XNOR2x1 | XNOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-XNOR2x1 | XNOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-XNOR2x1 | XNOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-XNOR2x1 | XNOR2x1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":6,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-DHLx1 | DHLx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-DHLx1 | DHLx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-DHLx1 | DHLx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-DHLx1 | DHLx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["CLK","D"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":5,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-DFFHQNx1 | DFFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-DFFHQNx1 | DFFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-DFFHQNx1 | DFFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-DFFHQNx1 | DFFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["CLK","D"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":7,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-INVx2 | INVx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,7.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-INVx2 | INVx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,5.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-INVx2 | INVx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-INVx2 | INVx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-INVx4 | INVx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[12.0,13.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-INVx4 | INVx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[12.0,11.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-INVx4 | INVx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-INVx4 | INVx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-BUFx2 | BUFx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-BUFx2 | BUFx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-BUFx2 | BUFx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-BUFx2 | BUFx2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":4,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-BUFx4 | BUFx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,7.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-BUFx4 | BUFx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,5.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-BUFx4 | BUFx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-BUFx4 | BUFx4_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":4,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NAND2x2 | NAND2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,7.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NAND2x2 | NAND2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,5.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NAND2x2 | NAND2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NAND2x2 | NAND2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NOR2x2 | NOR2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,7.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NOR2x2 | NOR2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[6.0,5.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":2,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NOR2x2 | NOR2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NOR2x2 | NOR2x2_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-SDFHQNx1 | SDFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-SDFHQNx1 | SDFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-SDFHQNx1 | SDFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-SDFHQNx1 | SDFHQNx1_A7S_75t_R | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","net.unmatched"],"rejected_pins":["CLK","D"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":20,"hints.rejected":2,"net.unmatched":8,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-INVx1_LVT | INVx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-INVx1_LVT | INVx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-INVx1_LVT | INVx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-INVx1_LVT | INVx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-INVx1_SLVT | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-INVx1_SLVT | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-INVx1_SLVT | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-INVx1_SLVT | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","Y"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NAND2x1_LVT | NAND2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NAND2x1_LVT | NAND2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NAND2x1_LVT | NAND2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NAND2x1_LVT | NAND2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NAND2x1_SLVT | NAND2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NAND2x1_SLVT | NAND2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NAND2x1_SLVT | NAND2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NAND2x1_SLVT | NAND2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NOR2x1_LVT | NOR2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NOR2x1_LVT | NOR2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NOR2x1_LVT | NOR2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NOR2x1_LVT | NOR2x1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-NOR2x1_SLVT | NOR2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-NOR2x1_SLVT | NOR2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-NOR2x1_SLVT | NOR2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":2,"topology":1,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-NOR2x1_SLVT | NOR2x1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["A","B"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":2,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-DFFHQNx1_LVT | DFFHQNx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-DFFHQNx1_LVT | DFFHQNx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-DFFHQNx1_LVT | DFFHQNx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-DFFHQNx1_LVT | DFFHQNx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["CLK","D"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":7,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin+1-DFFHQNx1_SLVT | DFFHQNx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,4.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-nfin-1-DFFHQNx1_SLVT | DFFHQNx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.property","hints.rejected","topology"],"nfin":[[3.0,2.0]],"category_counts":{"device.finfet_bulk_tied":2,"device.property":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-netswap-DFFHQNx1_SLVT | DFFHQNx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected","topology"],"nfin":[],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":1,"hints.rejected":1,"topology":2,"topology.top_level_pins_anchored":1}} |
| lvs-pinswap-DFFHQNx1_SLVT | DFFHQNx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.unmatched","hints.rejected"],"rejected_pins":["CLK","D"],"category_counts":{"device.finfet_bulk_tied":2,"device.unmatched":7,"hints.rejected":2,"topology.top_level_pins_anchored":1}} |
| drawn-gate-off-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"fail","failed":["GATE.X"],"drc_status":"violations","rule_counts":{"GATE.ACTIVE.EX.2":2,"GATE.ACTIVE.S.4":2,"GATE.GRID.1":4,"GCUT.GATE.EX.1":2,"GCUT.GATE.S.2":1,"LIG.GATE.AUX.1":1,"LIG.GATE.EX.1":1,"SDT.GATE.S.2":4}} |
| drawn-fin-off-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"fail","failed":["FIN.Y"],"drc_status":"violations","rule_counts":{"ACTIVE.FIN.EX.1":2,"FIN.GRID.1":8}} |
| lvt-active-side-enclosure | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"LVT.ACTIVE.EN.1":2}} |
| lvt-active-end-enclosure | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"LVT.ACTIVE.EN.2":1}} |
| lvt-gate-side-extension | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"GATE.AUX.1":1,"GATE.W.1":1,"LVT.GATE.EX.1":1,"NSELECT.GATE.EX.1":1}} |
| lvt-gate-end-extension | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"LVT.GATE.EX.2":1,"NSELECT.GATE.EX.2":1}} |
| lvt-height | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"LVT.W.2":1}} |
| slvt-active-side-enclosure | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"violations","rule_counts":{"SLVT.ACTIVE.EN.1":2}} |
| slvt-active-end-enclosure | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"violations","rule_counts":{"SLVT.ACTIVE.EN.2":1}} |
| slvt-gate-side-extension | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"violations","rule_counts":{"GATE.AUX.1":1,"GATE.W.1":1,"NSELECT.GATE.EX.1":1,"SLVT.GATE.EX.1":1}} |
| slvt-gate-end-extension | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"violations","rule_counts":{"NSELECT.GATE.EX.2":1,"SLVT.GATE.EX.2":1}} |
| slvt-height | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"violations","rule_counts":{"SLVT.W.2":1}} |
| vt-overlap | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"VT.AUX.2":1}} |
| lvs-lvt-vs-rvt-cdl | INVx1_A7S_75t_LVT | CAUGHT | {"status":"mismatch","error_categories":["device.class","hints.rejected","topology"],"device_class":[{"layout":"\\$1","reference":"M0","layout_class":"nmos_lvt","reference_class":"nmos_rvt"},{"layout":"\\$2","reference":"M1","layout_class":"pmos_lvt","reference_class":"pmos_rvt"}],"category_counts":{"device.class":2,"device.finfet_bulk_tied":2,"hints.rejected":3,"topology":5,"topology.top_level_pins_anchored":1}} |
| lvs-slvt-vs-rvt-cdl | INVx1_A7S_75t_SLVT | CAUGHT | {"status":"mismatch","error_categories":["device.class","hints.rejected","topology"],"device_class":[{"layout":"\\$1","reference":"M0","layout_class":"nmos_slvt","reference_class":"nmos_rvt"},{"layout":"\\$2","reference":"M1","layout_class":"pmos_slvt","reference_class":"pmos_rvt"}],"category_counts":{"device.class":2,"device.finfet_bulk_tied":2,"hints.rejected":3,"topology":5,"topology.top_level_pins_anchored":1}} |
| mixed-row-cut-lvt-marker | INVx1_A7S_75t_LVT | CAUGHT | {"status":"violations","rule_counts":{"LVT.ACTIVE.EN.1":2}} |
| drawn-well-vertical-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"WELL.W.2":1}} |
| drawn-well-vertical-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"WELL.S.1":1}} |
| drawn-well-horizontal-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"WELL.S.2":1}} |
| drawn-well-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"WELL.A.1A":1,"WELL.W.2":1}} |
| drawn-well-hole-area | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"WELL.A.1B":1,"WELL.S.1":1,"WELL.W.1":2}} |
| drawn-m5-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.AUX.1":2,"M5.W.1":1}} |
| drawn-m5-max-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.W.2":1}} |
| drawn-m5-width-step | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.W.3":1}} |
| drawn-m5-min-length | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.W.5":1}} |
| drawn-m5-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.AUX.1":4,"M5.AUX.2":2,"M5.S.1":1}} |
| drawn-m5-end-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.S.2":1}} |
| drawn-m5-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.AUX.1":4}} |
| drawn-m5-track | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.AUX.2":4}} |
| drawn-m5-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M5.AUX.3":1}} |
| drawn-m6-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.1":2,"M6.W.1":1}} |
| drawn-m6-max-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.W.2":1}} |
| drawn-m6-width-step | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.W.3":1}} |
| drawn-m6-min-length | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.W.5":1}} |
| drawn-m6-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.1":4,"M6.AUX.2":2,"M6.S.1":1}} |
| drawn-m6-end-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.S.2":1}} |
| drawn-m6-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.1":4}} |
| drawn-m6-track | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.2":4}} |
| drawn-m6-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.3":1}} |
| drawn-m7-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.AUX.1":2,"M7.W.1":1}} |
| drawn-m7-max-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.W.2":1}} |
| drawn-m7-width-step | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.W.3":1}} |
| drawn-m7-min-length | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.W.5":1}} |
| drawn-m7-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.AUX.1":4,"M7.AUX.2":2,"M7.S.1":1}} |
| drawn-m7-end-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.S.2":1}} |
| drawn-m7-grid | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.AUX.1":4}} |
| drawn-m7-track | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.AUX.2":4}} |
| drawn-m7-bend | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M7.AUX.3":1}} |
| drawn-v4-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.W.1":1}} |
| drawn-v4-enclosed | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.AUX.1":1}} |
| drawn-v4-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.S.1":1}} |
| drawn-v4-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M4.AUX.1":4,"M4.AUX.2":4,"V4.S.3":2}} |
| drawn-v4-m4-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.M4.EN.1":1}} |
| drawn-v4-m5-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.M5.EN.2":1}} |
| drawn-v4-m5-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V4.M5.AUX.2":2}} |
| drawn-v5-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.W.1":1}} |
| drawn-v5-enclosed | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.AUX.1":1}} |
| drawn-v5-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.S.1":1}} |
| drawn-v5-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.1":4,"M6.AUX.2":4,"V5.S.3":2}} |
| drawn-v5-m5-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.M5.EN.1":1}} |
| drawn-v5-m6-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.M6.EN.2":1}} |
| drawn-v5-m6-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V5.M6.AUX.2":2}} |
| drawn-v6-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.W.1":1}} |
| drawn-v6-enclosed | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.AUX.1":1}} |
| drawn-v6-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.S.1":1}} |
| drawn-v6-corner-spacing | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"M6.AUX.1":4,"M6.AUX.2":4,"V6.S.3":2}} |
| drawn-v6-m6-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.M6.EN.1":1}} |
| drawn-v6-m7-enclosure | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.M7.EN.2":1}} |
| drawn-v6-m7-width | INVx1_A7S_75t_R | CAUGHT | {"status":"violations","rule_counts":{"V6.M7.AUX.2":2}} |

Rules fired by a control on a drawn cell (203): `ACTIVE.A.1A`, `ACTIVE.A.1B`, `ACTIVE.AUX.1`, `ACTIVE.FIN.EX.1`, `ACTIVE.S.1`, `ACTIVE.S.2A`, `ACTIVE.S.2B`, `ACTIVE.W.1`, `ACTIVE.W.2`, `ACTIVE.W.3`, `ACTIVE.WELL.EN.1`, `ACTIVE.WELL.S.4`, `FIN.AUX.1`, `FIN.GRID.1`, `FIN.S.1`, `FIN.W.1`, `FIN.W.2`, `GATE.ACTIVE.AUX.3`, `GATE.ACTIVE.EX.1`, `GATE.ACTIVE.EX.2`, `GATE.ACTIVE.S.4`, `GATE.AUX.1`, `GATE.GRID.1`, `GATE.S.1`, `GATE.S.2`, `GATE.S.3`, `GATE.W.1`, `GATE.W.2`, `GCUT.ACTIVE.S.1`, `GCUT.AUX.1`, `GCUT.AUX.2`, `GCUT.AUX.3`, `GCUT.GATE.EX.1`, `GCUT.GATE.S.2`, `GCUT.S.3`, `GCUT.W.1`, `LIG.A.1`, `LIG.GATE.A.3`, `LIG.GATE.AUX.1`, `LIG.GATE.EX.1`, `LIG.GATE.S.10`, `LIG.GATE.S.9A`, `LIG.GATE.S.9B`, `LIG.GCUT.S.11`, `LIG.LISD.A.2`, `LIG.LISD.OV.1`, `LIG.LISD.S.6`, `LIG.LISD.S.7`, `LIG.S.1`, `LIG.S.2`, `LIG.S.3`, `LIG.S.4`, `LIG.S.5`, `LIG.SDT.S.8`, `LIG.W.1`, `LISD.A.1`, `LISD.S.1`, `LISD.S.2`, `LISD.S.3`, `LISD.W.1`, `LVT.ACTIVE.EN.1`, `LVT.ACTIVE.EN.2`, `LVT.GATE.EX.1`, `LVT.GATE.EX.2`, `LVT.W.1`, `LVT.W.2`, `M1.A.1`, `M1.S.1`, `M1.S.2`, `M1.S.3`, `M1.S.4`, `M1.S.5`, `M1.S.6`, `M1.W.1`, `M2.A.1`, `M2.S.1`, `M2.S.2`, `M2.S.3`, `M2.S.4`, `M2.S.5`, `M2.S.6`, `M2.W.1`, `M3.A.1`, `M3.S.1`, `M3.S.2`, `M3.S.3`, `M3.S.4`, `M3.S.5`, `M3.S.6`, `M3.W.1`, `M4.AUX.1`, `M4.AUX.2`, `M4.AUX.3`, `M4.S.1`, `M4.S.2`, `M4.W.1`, `M4.W.2`, `M4.W.3`, `M4.W.5`, `M5.AUX.1`, `M5.AUX.2`, `M5.AUX.3`, `M5.S.1`, `M5.S.2`, `M5.W.1`, `M5.W.2`, `M5.W.3`, `M5.W.5`, `M6.AUX.1`, `M6.AUX.2`, `M6.AUX.3`, `M6.S.1`, `M6.S.2`, `M6.W.1`, `M6.W.2`, `M6.W.3`, `M6.W.5`, `M7.AUX.1`, `M7.AUX.2`, `M7.AUX.3`, `M7.S.1`, `M7.S.2`, `M7.W.1`, `M7.W.2`, `M7.W.3`, `M7.W.5`, `NSELECT.ACTIVE.EN.1`, `NSELECT.ACTIVE.EN.2`, `NSELECT.GATE.EX.1`, `NSELECT.GATE.EX.2`, `NSELECT.PSELECT.AUX.1`, `NSELECT.W.1`, `NSELECT.W.2`, `PSELECT.ACTIVE.EN.1`, `PSELECT.ACTIVE.EN.2`, `PSELECT.GATE.EX.1`, `PSELECT.GATE.EX.2`, `PSELECT.W.1`, `PSELECT.W.2`, `SDT.ACTIVE.AUX.2`, `SDT.ACTIVE.AUX.3`, `SDT.ACTIVE.OV.1`, `SDT.GATE.AUX.1`, `SDT.GATE.S.2`, `SDT.LISD.AUX.4`, `SDT.LISD.OV.2`, `SDT.S.1`, `SDT.W.1`, `SDT.W.2`, `SDT.W.3`, `SLVT.ACTIVE.EN.1`, `SLVT.ACTIVE.EN.2`, `SLVT.GATE.EX.1`, `SLVT.GATE.EX.2`, `SLVT.W.1`, `SLVT.W.2`, `V0.AUX.1`, `V0.LIG.A.1`, `V0.M1.EN.1`, `V0.W.1`, `V1.AUX.1`, `V1.M1.EN.1`, `V1.M2.EN.2`, `V1.W.1`, `V2.AUX.1`, `V2.M2.EN.1`, `V2.M3.EN.2`, `V2.W.1`, `V3.AUX.1`, `V3.M3.EN.1`, `V3.M4.AUX.2`, `V3.M4.EN.2`, `V3.W.1`, `V4.AUX.1`, `V4.M4.EN.1`, `V4.M5.AUX.2`, `V4.M5.EN.2`, `V4.S.1`, `V4.S.3`, `V4.W.1`, `V5.AUX.1`, `V5.M5.EN.1`, `V5.M6.AUX.2`, `V5.M6.EN.2`, `V5.S.1`, `V5.S.3`, `V5.W.1`, `V6.AUX.1`, `V6.M6.EN.1`, `V6.M7.AUX.2`, `V6.M7.EN.2`, `V6.S.1`, `V6.S.3`, `V6.W.1`, `VT.AUX.2`, `WELL.A.1A`, `WELL.A.1B`, `WELL.GATE.EX.1`, `WELL.GATE.EX.2`, `WELL.S.1`, `WELL.S.2`, `WELL.W.1`, `WELL.W.2`.

Rules counted as exercised only as an incidental fire inside another control's rule_counts, pinned by no control's expect_rule (**incidentally exercised**, 34): `ACTIVE.A.1A`, `ACTIVE.AUX.1`, `ACTIVE.S.2B`, `ACTIVE.W.2`, `ACTIVE.WELL.EN.1`, `FIN.S.1`, `GATE.ACTIVE.AUX.3`, `GATE.ACTIVE.EX.2`, `GATE.ACTIVE.S.4`, `GATE.S.1`, `GATE.S.2`, `GATE.W.2`, `GCUT.AUX.1`, `GCUT.AUX.2`, `GCUT.AUX.3`, `GCUT.GATE.EX.1`, `GCUT.GATE.S.2`, `LIG.A.1`, `LIG.GATE.AUX.1`, `LIG.GATE.S.9A`, `LIG.GATE.S.9B`, `LISD.S.1`, `NSELECT.ACTIVE.EN.1`, `NSELECT.PSELECT.AUX.1`, `SDT.ACTIVE.AUX.2`, `SDT.ACTIVE.AUX.3`, `SDT.GATE.AUX.1`, `SDT.LISD.AUX.4`, `SDT.S.1`, `V0.AUX.1`, `V1.AUX.1`, `V2.AUX.1`, `V3.AUX.1`, `WELL.GATE.EX.1`.

Rules with no control that fires them on a drawn cell, **unexercised** (71 of 272); a clean result says nothing about these until a control makes them fire:

- GEOMETRY (1): `GEOMETRY.NONORTHOGONAL`
- M8 (10): `M8.A.1`, `M8.L.1`, `M8.S.1`, `M8.S.2`, `M8.S.3`, `M8.W.1`, `M8.W.2`, `M8.W.3`, `M8.W.4`, `M8.W.5`
- M9 (10): `M9.A.1`, `M9.L.1`, `M9.S.1`, `M9.S.2`, `M9.S.3`, `M9.W.1`, `M9.W.2`, `M9.W.3`, `M9.W.4`, `M9.W.5`
- SRAM (23): `SRAM.ACTIVE.A.2A`, `SRAM.ACTIVE.A.2B`, `SRAM.ACTIVE.AUX.2`, `SRAM.ACTIVE.WELL.EN.2`, `SRAM.ACTIVE.WELL.S.5`, `SRAM.LIG.AUX.2`, `SRAM.LIG.GATE.A.4`, `SRAM.LIG.GATE.OV.2`, `SRAM.LISD.AUX.1`, `SRAM.LISD.S.4`, `SRAM.LVT.ACTIVE.EN.3`, `SRAM.LVT.ACTIVE.EN.4`, `SRAM.NSELECT.ACTIVE.EN.3`, `SRAM.NSELECT.ACTIVE.EN.4`, `SRAM.PSELECT.ACTIVE.EN.3`, `SRAM.PSELECT.ACTIVE.EN.4`, `SRAM.SDT.ACTIVE.OV.3`, `SRAM.SDT.LISD.OV.4`, `SRAM.SDT.W.4`, `SRAM.SLVT.ACTIVE.EN.3`, `SRAM.SLVT.ACTIVE.EN.4`, `SRAM.SRAMVT.ACTIVE.EN.3`, `SRAM.SRAMVT.ACTIVE.EN.4`
- SRAMVT (6): `SRAMVT.ACTIVE.EN.1`, `SRAMVT.ACTIVE.EN.2`, `SRAMVT.GATE.EX.1`, `SRAMVT.GATE.EX.2`, `SRAMVT.W.1`, `SRAMVT.W.2`
- THICKOX (4): `THICKOX.ACTIVE.EN`, `THICKOX.ACTIVE.W`, `THICKOX.GATE.L`, `THICKOX.S`
- V7 (5): `V7.AUX.1`, `V7.M7.EN.1`, `V7.M8.EN.2`, `V7.S.1`, `V7.S.3`
- V8 (6): `V8.AUX.1`, `V8.M8.EN.1`, `V8.M9.EN.2`, `V8.S.1`, `V8.S.2`, `V8.W.1`
- V9 (6): `V9.AUX.1`, `V9.M9.EN.1`, `V9.PAD.EN.2`, `V9.S.1`, `V9.S.2`, `V9.W.1`
