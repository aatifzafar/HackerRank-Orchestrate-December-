# Phase 3 Validation Report — 37 Sample Requests

- **Sample Requests Processed**: 37
- **Unhandled Errors**: 0
- **Total Runtime**: 0.081s (2.2 ms/case)

## Per-Case Diagnostic Summary

| Case | Campaign | as_of | Budget | Ads | Elig. Scopes | Deliveries | Conf. Outcomes | Pending (Out/Sec) | Primary Objective & Metrics | Secondary Status | Spending Capacity | Errors |
| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | :---: | :--- | :--- | :--- | :--- |
| `case_01` | `campaign_03` | `2026-06-05` | $180 | 8 | 2 | 4 | 4 | 0/1 | `cost_per_outcome`: ad_13@scope_110:6.0(confirmed); ad_12@scope_110:9.0(confirmed); ad_13@scope_29:6.0(confirmed)... | 12.0%(confirmed,ok=False); 4.0%(confirmed,ok=True)... | scope_110/ad_12:$55.0(bounded); scope_29/None:$110.0(partial_limits_known) | None |
| `case_02` | `campaign_01` | `2026-01-17` | $171 | 9 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_03@scope_54:5.0(confirmed); ad_01@scope_40:4.7692(confirmed); ad_03@scope_40:5.8(confirmed)... | 7.1429%(confirmed,ok=True); 7.1429%(confirmed,ok=True)... | scope_40/None:$77.0(partial_limits_known); scope_54/None:$77.0(partial_limits_known) | None |
| `case_03` | `campaign_02` | `2026-12-11` | $185 | 6 | 2 | 10 | 10 | 0/2 | `max_confirmed_outcomes`: ad_08@scope_115:17(confirmed); ad_06@scope_115:14(confirmed); ad_09@scope_115:8(confirmed)... | 19.0476%(confirmed,ok=False); 6.6667%(confirmed,ok=False)... | scope_115/None:$0.0(unavailable_zero_capacity); scope_76/None:$73.0(partial_limits_known) | None |
| `case_04` | `campaign_03` | `2026-05-26` | $165 | 8 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_14@scope_69:3.3684(confirmed); ad_16@scope_69:3.9412(confirmed); ad_12@scope_103:4.2941(confirmed)... | 18.4211%(confirmed,ok=False); 3.3333%(confirmed,ok=True)... | scope_103/None:$0.0(unavailable_zero_capacity); scope_69/None:$81.0(partial_limits_known) | None |
| `case_05` | `campaign_04` | `2026-12-07` | $182 | 7 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_22@scope_88:3.7895(confirmed); ad_21@scope_88:4.0(confirmed); ad_18@scope_117:4.0(confirmed)... | None%(pending,ok=None); 6.6667%(confirmed,ok=True)... | scope_117/None:$87.0(partial_limits_known); scope_88/None:$74.0(partial_limits_known) | None |
| `case_06` | `campaign_05` | `2026-02-04` | $160 | 8 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_27@scope_02:2.8333(confirmed); ad_24@scope_104:4.7333(confirmed); ad_25@scope_104:5.75(confirmed)... | 5.2632%(confirmed,ok=True); None%(pending,ok=None)... | scope_02/None:$74.0(partial_limits_known); scope_104/None:$95.0(partial_limits_known) | None |
| `case_07` | `campaign_06` | `2026-03-10` | $200 | 8 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_30@scope_92:9.8571(confirmed); ad_29@scope_48:5.2143(confirmed); ad_28@scope_92:4.7143(confirmed)... | 12.5%(confirmed,ok=True); 17.6471%(confirmed,ok=False)... | scope_48/None:$78.0(partial_limits_known); scope_92/None:$65.0(partial_limits_known) | None |
| `case_08` | `campaign_07` | `2026-05-07` | $131 | 6 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_32@scope_119:6.4167(confirmed); ad_33@scope_24:8.4286(confirmed); ad_35@scope_119:3.2(confirmed)... | None%(pending,ok=None); 12.5%(confirmed,ok=False)... | scope_119/None:$82.0(partial_limits_known); scope_24/None:$0.0(unavailable_zero_capacity) | None |
| `case_09` | `campaign_08` | `2026-11-07` | $200 | 8 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_38@scope_118:3.2778(confirmed); ad_40@scope_118:3.8462(confirmed); ad_37@scope_90:2.8(confirmed)... | 5.2632%(confirmed,ok=True); 7.1429%(confirmed,ok=True)... | scope_118/None:$98.0(partial_limits_known); scope_90/None:$66.0(partial_limits_known) | None |
| `case_10` | `campaign_09` | `2026-03-21` | $177 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_42@scope_42:3.0588(confirmed); ad_45@scope_42:10.3333(confirmed); ad_45@scope_36:8.5556(confirmed)... | 19.0476%(confirmed,ok=False); 14.2857%(confirmed,ok=False)... | scope_36/None:$77.0(partial_limits_known); scope_42/None:$103.0(partial_limits_known) | None |
| `case_11` | `campaign_10` | `2026-08-07` | $200 | 6 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_47@scope_17:3.7333(confirmed); ad_49@scope_17:6.8(confirmed); ad_48@scope_96:4.625(confirmed)... | 93.75%(confirmed,ok=True); 90.9091%(confirmed,ok=False)... | scope_17/None:$78.0(partial_limits_known); scope_96/None:$66.0(partial_limits_known) | None |
| `case_12` | `campaign_11` | `2026-12-16` | $125 | 5 | 2 | 8 | 8 | 0/2 | `net_value`: ad_51@scope_46:436.0(confirmed); ad_53@scope_46:343.0(confirmed); ad_50@scope_46:150.0(confirmed)... | 17.3913%(confirmed,ok=False); 5.8824%(confirmed,ok=True)... | scope_101/None:$75.0(partial_limits_known); scope_46/None:$89.0(partial_limits_known) | None |
| `case_13` | `campaign_12` | `2026-01-19` | $200 | 6 | 2 | 8 | 8 | 0/5 | `cost_per_outcome`: ad_57@scope_105:4.6875(confirmed); ad_56@scope_105:8.125(confirmed); ad_54@scope_25:5.6429(confirmed)... | 25.0%(confirmed,ok=False); None%(pending,ok=None)... | scope_105/None:$69.0(partial_limits_known); scope_25/None:$85.0(partial_limits_known) | None |
| `case_14` | `campaign_13` | `2026-04-01` | $160 | 7 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_62@scope_14:6.1111(confirmed); ad_59@scope_57:4.2941(confirmed); ad_60@scope_57:7.0(confirmed)... | 90.0%(confirmed,ok=True); 94.4444%(confirmed,ok=True)... | scope_14/None:$88.0(partial_limits_known); scope_57/None:$69.0(partial_limits_known) | None |
| `case_15` | `campaign_14` | `2026-09-20` | $171 | 6 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_66@scope_99:3.5909(confirmed); ad_65@scope_99:4.0(confirmed); ad_65@scope_73:3.5789(confirmed)... | 18.5185%(confirmed,ok=False); None%(pending,ok=None)... | scope_73/None:$0.0(unavailable_zero_capacity); scope_99/None:$70.0(partial_limits_known) | None |
| `case_16` | `campaign_15` | `2026-12-17` | $200 | 5 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_67@scope_93:4.0(confirmed); ad_67@scope_121:2.95(confirmed); ad_69@scope_121:4.3571(confirmed)... | None%(pending,ok=None); 20.0%(confirmed,ok=False)... | scope_121/None:$89.0(partial_limits_known); scope_93/ad_69:$30.0(bounded) | None |
| `case_17` | `campaign_16` | `2026-05-10` | $128 | 6 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_71@scope_114:3.6471(confirmed); ad_74@scope_114:5.0769(confirmed); ad_73@scope_63:4.0(confirmed)... | None%(pending,ok=None); 7.1429%(confirmed,ok=True)... | scope_114/ad_71:$0.0(unavailable_zero_capacity); scope_114/ad_74:$0.0(unavailable_zero_capacity)... | None |
| `case_18` | `campaign_17` | `2026-04-13` | $200 | 6 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_79@scope_122:11.0(confirmed); ad_80@scope_12:11.8333(confirmed); ad_80@scope_122:4.5(confirmed)... | 12.5%(confirmed,ok=True); 14.2857%(confirmed,ok=True)... | scope_12/None:$78.0(partial_limits_known); scope_122/None:$68.0(partial_limits_known) | None |
| `case_19` | `campaign_18` | `2026-07-07` | $182 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_83@scope_74:4.8667(confirmed); ad_81@scope_28:2.6364(confirmed); ad_81@scope_74:3.6364(confirmed)... | 6.25%(confirmed,ok=True); 18.5185%(confirmed,ok=False)... | scope_28/None:$0.0(unavailable_zero_capacity); scope_74/None:$81.0(partial_limits_known) | None |
| `case_20` | `campaign_19` | `2026-11-27` | $191 | 11 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_90@scope_09:2.9524(confirmed); ad_90@scope_34:2.6957(confirmed); ad_87@scope_34:2.8(confirmed)... | 19.2308%(confirmed,ok=False); 17.8571%(confirmed,ok=False)... | scope_09/None:$74.0(partial_limits_known); scope_34/None:$94.0(partial_limits_known) | None |
| `case_21` | `campaign_20` | `2026-09-30` | $154 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_92@scope_68:3.9375(confirmed); ad_93@scope_08:4.2105(confirmed); ad_92@scope_08:6.1111(confirmed)... | 5.8824%(confirmed,ok=True); 17.3913%(confirmed,ok=False)... | scope_08/None:$71.0(partial_limits_known); scope_68/None:$99.0(partial_limits_known) | None |
| `case_22` | `campaign_21` | `2026-10-16` | $200 | 5 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_98@scope_109:2.95(confirmed); ad_97@scope_109:4.5333(confirmed); ad_100@scope_23:3.45(confirmed)... | 18.1818%(confirmed,ok=False); None%(pending,ok=None)... | scope_109/None:$78.0(partial_limits_known); scope_23/None:$78.0(partial_limits_known) | None |
| `case_23` | `campaign_22` | `2026-07-19` | $137 | 7 | 2 | 10 | 10 | 0/2 | `cost_per_outcome`: ad_102@scope_79:3.5(confirmed); ad_101@scope_79:5.3333(confirmed); ad_102@scope_59:3.0(confirmed)... | 4.3478%(confirmed,ok=True); 7.6923%(confirmed,ok=True)... | scope_59/None:$77.0(partial_limits_known); scope_79/None:$0.0(unavailable_zero_capacity) | None |
| `case_24` | `campaign_23` | `2026-10-08` | $177 | 9 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_112@scope_38:6.3077(confirmed); ad_111@scope_38:6.6364(confirmed); ad_112@scope_66:6.7273(confirmed)... | None%(pending,ok=None); 8.3333%(confirmed,ok=False)... | scope_38/None:$84.0(partial_limits_known); scope_66/None:$98.0(partial_limits_known) | None |
| `case_25` | `campaign_24` | `2026-02-15` | $171 | 8 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_116@scope_53:4.1538(confirmed); ad_115@scope_94:4.1176(confirmed); ad_113@scope_94:3.3333(confirmed)... | None%(pending,ok=None); 80.9524%(confirmed,ok=False)... | scope_53/None:$0.0(unavailable_zero_capacity); scope_94/None:$65.0(partial_limits_known) | None |
| `case_26` | `campaign_25` | `2026-07-23` | $162 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_117@scope_113:5.8571(confirmed); ad_118@scope_113:5.0909(confirmed); ad_117@scope_70:7.1111(confirmed)... | None%(pending,ok=None); 8.3333%(confirmed,ok=True)... | scope_113/None:$87.0(partial_limits_known); scope_70/ad_120:$25.0(bounded) | None |
| `case_27` | `campaign_26` | `2026-06-27` | $197 | 5 | 2 | 8 | 8 | 0/2 | `net_value`: ad_126@scope_26:727.0(confirmed); ad_125@scope_26:345.0(confirmed); ad_124@scope_07:688.0(confirmed)... | 17.3913%(confirmed,ok=False); 9.0909%(confirmed,ok=False)... | scope_07/None:$86.0(partial_limits_known); scope_26/None:$84.0(partial_limits_known) | None |
| `case_28` | `campaign_27` | `2026-05-18` | $177 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_127@scope_81:2.7(confirmed); ad_129@scope_22:4.7692(confirmed); ad_127@scope_22:2.7826(confirmed)... | 4.7619%(confirmed,ok=True); 7.1429%(confirmed,ok=True)... | scope_22/None:$78.0(partial_limits_known); scope_81/None:$76.0(partial_limits_known) | None |
| `case_29` | `campaign_28` | `2026-09-08` | $145 | 5 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_132@scope_55:4.0(confirmed); ad_131@scope_55:5.2(confirmed); ad_134@scope_47:5.0(confirmed)... | 93.75%(confirmed,ok=True); None%(pending,ok=None)... | scope_47/None:$0.0(unavailable_zero_capacity); scope_55/None:$96.0(partial_limits_known) | None |
| `case_30` | `campaign_29` | `2026-10-21` | $188 | 8 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_137@scope_27:3.9286(confirmed); ad_136@scope_27:7.1818(confirmed); ad_135@scope_27:3.8824(confirmed)... | 6.6667%(confirmed,ok=True); None%(pending,ok=None)... | scope_27/None:$81.0(partial_limits_known); scope_71/None:$71.0(partial_limits_known) | None |
| `case_31` | `campaign_30` | `2026-11-26` | $151 | 7 | 2 | 8 | 8 | 0/2 | `cost_per_outcome`: ad_139@scope_82:3.0588(confirmed); ad_142@scope_82:4.3333(confirmed); ad_141@scope_61:3.7(confirmed)... | 5.5556%(confirmed,ok=True); None%(pending,ok=None)... | scope_61/None:$79.0(partial_limits_known); scope_82/None:$79.0(partial_limits_known) | None |
| `case_32` | `campaign_22` | `2026-07-12` | $40 | 7 | 1 | 2 | 2 | 0/0 | `cost_per_outcome`: ad_102@scope_123:2.0(confirmed); ad_101@scope_123:3.0(confirmed) | 2.0%(confirmed,ok=True); 3.0%(confirmed,ok=True) | scope_123/None:$40.0(partial_limits_known) | None |
| `case_33` | `campaign_19` | `2026-11-18` | $50 | 11 | 1 | 1 | 1 | 0/0 | `cost_per_outcome`: ad_85@scope_124:4.0(confirmed) | 4.0%(confirmed,ok=True) | scope_124/None:$50.0(partial_limits_known) | None |
| `case_34` | `campaign_03` | `2026-06-15` | $0 | 8 | 1 | 1 | 1 | 0/0 | `cost_per_outcome`: ad_13@scope_125:6.0(confirmed) | 7.1429%(confirmed,ok=True) | scope_125/None:$0.0(unavailable_zero_capacity) | None |
| `case_35` | `campaign_17` | `2026-04-15` | $70 | 6 | 1 | 2 | 2 | 0/0 | `cost_per_outcome`: ad_75@scope_126:3.0(confirmed); ad_76@scope_126:5.0(confirmed) | 10.0%(confirmed,ok=True); 10.0%(confirmed,ok=True) | scope_126/ad_75:$0.0(unavailable_zero_capacity); scope_126/ad_76:$50.0(bounded) | None |
| `case_636` | `campaign_30` | `2026-11-22` | $150 | 7 | 1 | 2 | 2 | 0/0 | `cost_per_outcome`: ad_139@scope_327:4.2105(confirmed); ad_142@scope_327:3.6364(confirmed) | 5.0%(confirmed,ok=True); 8.3333%(confirmed,ok=False) | scope_327/ad_139:$90.0(bounded) | None |
| `case_637` | `campaign_30` | `2026-11-22` | $150 | 7 | 1 | 2 | 2 | 0/0 | `cost_per_outcome`: ad_139@scope_328:4.2105(confirmed); ad_142@scope_328:3.6364(confirmed) | 5.0%(confirmed,ok=True); 8.3333%(confirmed,ok=False) | scope_328/ad_139:$120.0(bounded) | None |

## Unusual Cases & Data Layer Handling

- `case_01`: 0 pending outcome(s), 1 pending secondary report(s).
- `case_02`: excluded 2 ineligible scope(s).
- `case_02`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_03`: excluded 2 ineligible scope(s).
- `case_03`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_04`: excluded 2 ineligible scope(s).
- `case_04`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_05`: excluded 2 ineligible scope(s).
- `case_05`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_06`: excluded 2 ineligible scope(s).
- `case_06`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_07`: excluded 2 ineligible scope(s).
- `case_07`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_08`: excluded 2 ineligible scope(s).
- `case_08`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_09`: excluded 2 ineligible scope(s).
- `case_09`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_10`: excluded 2 ineligible scope(s).
- `case_10`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_11`: excluded 2 ineligible scope(s).
- `case_11`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_12`: excluded 2 ineligible scope(s).
- `case_12`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_13`: excluded 2 ineligible scope(s).
- `case_13`: 0 pending outcome(s), 5 pending secondary report(s).
- `case_14`: excluded 2 ineligible scope(s).
- `case_14`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_15`: excluded 2 ineligible scope(s).
- `case_15`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_16`: excluded 2 ineligible scope(s).
- `case_16`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_17`: excluded 2 ineligible scope(s).
- `case_17`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_18`: excluded 2 ineligible scope(s).
- `case_18`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_19`: excluded 2 ineligible scope(s).
- `case_19`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_20`: excluded 2 ineligible scope(s).
- `case_20`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_21`: excluded 2 ineligible scope(s).
- `case_21`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_22`: excluded 2 ineligible scope(s).
- `case_22`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_23`: excluded 2 ineligible scope(s).
- `case_23`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_24`: excluded 2 ineligible scope(s).
- `case_24`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_25`: excluded 2 ineligible scope(s).
- `case_25`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_26`: excluded 2 ineligible scope(s).
- `case_26`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_27`: excluded 2 ineligible scope(s).
- `case_27`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_28`: excluded 2 ineligible scope(s).
- `case_28`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_29`: excluded 2 ineligible scope(s).
- `case_29`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_30`: excluded 2 ineligible scope(s).
- `case_30`: 0 pending outcome(s), 2 pending secondary report(s).
- `case_31`: excluded 2 ineligible scope(s).
- `case_31`: 0 pending outcome(s), 2 pending secondary report(s).
