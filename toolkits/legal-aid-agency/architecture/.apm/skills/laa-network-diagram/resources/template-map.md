# Template_NetworkDiagram.drawio Cell Map

Quick-reference index of cell IDs, parent IDs, and absolute canvas coordinates `(x, y, w×h)` in `resources/Template_NetworkDiagram.drawio`. Use this instead of dumping the full `inspect` output. For full untruncated style or HTML value of any specific cell, run:

```bash
python3 scripts/drawio_helper.py inspect resources/Template_NetworkDiagram.drawio --cell <id>
```

## Layers (`parent="0"`)

| Layer ID | Name | Purpose |
| --- | --- | --- |
| `uiNeFE-CNM2AeCyciYuT-71` | Background | White canvas backdrop (`uiNeFE-CNM2AeCyciYuT-72`, `-1120,3360`, `4820×3490`) |
| `78gB0I-AgeketshrQ1jP-70` | VPC, AZs, subnets | AWS Account, VPC, subnets, NAT/IGW/TGW, observability, MP & Landing Zone |
| `1` | EKS | EKS cluster, control plane, Kubernetes API |
| `78gB0I-AgeketshrQ1jP-94` | Namespace boxes | Dashed namespace containers, GitHub repo icon, K8s note |
| `78gB0I-AgeketshrQ1jP-68` | Components | Icons, services, pods, ingress, RDS/ElastiCache/SQS, title block, edges |

## Title, Notes & CI/CD

| Cell ID | Parent | Abs `(x, y)` `w×h` | Label / Role |
| --- | --- | --- | --- |
| `uiNeFE-CNM2AeCyciYuT-78` | `78gB0I-AgeketshrQ1jP-68` | `(-940,3450)` `290×99` | Title block group |
| `78gB0I-AgeketshrQ1jP-130` | `uiNeFE-CNM2AeCyciYuT-78` | `(-940,3450)` `290×30` | Title (`Your APP`) |
| `78gB0I-AgeketshrQ1jP-131` | `uiNeFE-CNM2AeCyciYuT-78` | `(-940,3489)` `260×60` | Subtitle (`Author · Date`) |
| `78gB0I-AgeketshrQ1jP-154` | `78gB0I-AgeketshrQ1jP-94` | `(-150,3380)` `1700×142` | K8s Namespace explainer note |
| `PVIlh16mk6s07n4i5Msp-68` | `78gB0I-AgeketshrQ1jP-94` | `(-980,3686)` `105×107` | GitHub Repo (`Repo: github.com/...`) |
| `oesdlSJaKhZuyrLtqQ-U-16` | `78gB0I-AgeketshrQ1jP-68` | `(-723,3549)` `100×100` | Circle CI (remove if unused) |
| `PVIlh16mk6s07n4i5Msp-26` | `78gB0I-AgeketshrQ1jP-68` | `(-723,3692)` `95×95` | GitHub Actions |
| `78gB0I-AgeketshrQ1jP-126` | `78gB0I-AgeketshrQ1jP-68` | `(-400,3715)` `70×50` | CI/CD `internet` cloud |
| `PVIlh16mk6s07n4i5Msp-36` | `78gB0I-AgeketshrQ1jP-68` | `(-40,3680)` `100×120` | Amazon ECR |

## Cloud Platform Container & Inbound Flow

| Cell ID | Parent | Abs `(x, y)` `w×h` | Label / Role |
| --- | --- | --- | --- |
| `78gB0I-AgeketshrQ1jP-71` | `78gB0I-AgeketshrQ1jP-70` | `(-165,3600)` `3180×1740` | MOJ Cloud Platform - AWS Account |
| `78gB0I-AgeketshrQ1jP-73` | `78gB0I-AgeketshrQ1jP-70` | `(100,3880)` `2160×1200` | VPC |
| `bMPVFg5nPYRMg4SGivUp-76` | `78gB0I-AgeketshrQ1jP-68` | `(-550,4093)` `71×71` | Users |
| `bMPVFg5nPYRMg4SGivUp-74` | `78gB0I-AgeketshrQ1jP-68` | `(-400,4089)` `79.5×54` | Inbound `internet` cloud |
| `PVIlh16mk6s07n4i5Msp-27` | `78gB0I-AgeketshrQ1jP-68` | `(-90,3940)` `70×70` | Route 53 |
| `NR-kFywo6eIi-IkfSoki-2` | `78gB0I-AgeketshrQ1jP-71` | `(-145,4180)` `235×90` | Public DNS name note |
| `PVIlh16mk6s07n4i5Msp-39` | `78gB0I-AgeketshrQ1jP-68` | `(162,4077)` `78×78` | Network Load Balancer |
| `UMjhP1mE6FeDZN21ufX9-16` | `78gB0I-AgeketshrQ1jP-68` | `(356.5,4065.5)` `87.5×100` | NGINX Controller |

## EKS Cluster & Namespaces

| Cell ID | Parent | Abs `(x, y)` `w×h` | Label / Role |
| --- | --- | --- | --- |
| `PVIlh16mk6s07n4i5Msp-43` | `1` | `(310,3740)` `1380×1020` | EKS cluster box |
| `PVIlh16mk6s07n4i5Msp-42` | `1` | `(450,3780)` `130×60` | Kubernetes API |
| `PVIlh16mk6s07n4i5Msp-41` | `1` | `(580,3780)` `1010×60` | EKS control plane |
| `oesdlSJaKhZuyrLtqQ-U-10` | `78gB0I-AgeketshrQ1jP-94` | `(720,3926)` `800×344` | Namespace 1 dashed box |
| `sY6PpUHqOSmfk33W__ZP-1` | `78gB0I-AgeketshrQ1jP-68` | `(1220.4,3933)` `220×30` | Namespace 1 app title |
| `sY6PpUHqOSmfk33W__ZP-3` | `78gB0I-AgeketshrQ1jP-68` | `(680,4062.5)` `89×85.5` | Namespace 1 Ingress (`MODSEC`, `ALLOWED IPLIST`) |
| `mWChuJePdKlioKuYF3MH-3` | `78gB0I-AgeketshrQ1jP-68` | `(930,3997)` `90.6×87` | Namespace 1 `Your Service` |
| `fBo1960tYGuvM3dSGKtu-1..3` | `78gB0I-AgeketshrQ1jP-68` | `(1160..1240,3983)` `93.8×90` | Namespace 1 stacked Pod icons |
| `fBo1960tYGuvM3dSGKtu-5` | `78gB0I-AgeketshrQ1jP-68` | `(932.7,4130)` `94.8×91` | Namespace 1 `Extra Service` |
| `fBo1960tYGuvM3dSGKtu-6` | `78gB0I-AgeketshrQ1jP-68` | `(1162,4130.5)` `93.8×90` | Namespace 1 Extra Pod icon |
| `oesdlSJaKhZuyrLtqQ-U-37` | `78gB0I-AgeketshrQ1jP-94` | `(713.5,4360)` `806.5×350` | Namespace 2 dashed box (remove if single-namespace) |
| `sY6PpUHqOSmfk33W__ZP-2` | `78gB0I-AgeketshrQ1jP-68` | `(1250,4370)` `220×30` | Namespace 2 app title |
| `sY6PpUHqOSmfk33W__ZP-4` | `78gB0I-AgeketshrQ1jP-68` | `(660,4500)` `89×85.5` | Namespace 2 Ingress |
| `oesdlSJaKhZuyrLtqQ-U-25,29` | `78gB0I-AgeketshrQ1jP-68` | `(933,4417)` / `(926,4563)` | Namespace 2 Services |
| `oesdlSJaKhZuyrLtqQ-U-27,28,30,33` | `78gB0I-AgeketshrQ1jP-68` | `(1153..1235,4439..4564)` | Namespace 2 Pods |

## AWS Managed Services (Right Side of Cloud Platform)

| Cell ID | Parent | Abs `(x, y)` `w×h` | Label / Role |
| --- | --- | --- | --- |
| `oesdlSJaKhZuyrLtqQ-U-9` | `78gB0I-AgeketshrQ1jP-68` | `(1840,3953)` `120×120` | `RDS Security Group` dashed box |
| `oesdlSJaKhZuyrLtqQ-U-6` | `78gB0I-AgeketshrQ1jP-68` | `(1861,3979.5)` `78×78` | AWS RDS |
| `oesdlSJaKhZuyrLtqQ-U-7` | `78gB0I-AgeketshrQ1jP-68` | `(2018,3954)` `120×120` | `ElastiCache Security Group` dashed box |
| `oesdlSJaKhZuyrLtqQ-U-8` | `78gB0I-AgeketshrQ1jP-68` | `(2039,3979.5)` `78×69` | AWS Elastic Cache (in VPC) |
| `oesdlSJaKhZuyrLtqQ-U-13` | `78gB0I-AgeketshrQ1jP-71` | `(2445,3990)` `78×78` | AWS S3 Bucket |
| `oesdlSJaKhZuyrLtqQ-U-14` | `78gB0I-AgeketshrQ1jP-71` | `(2527,3999)` `52.5×66` | S3 Policy icon |
| `pZk7Z8i7J95PBGmMkjbi-4` | `78gB0I-AgeketshrQ1jP-68` | `(2450,4310)` `400×120` | SQS Queues group (`-5`, `-6` queue icons) |
| `pZk7Z8i7J95PBGmMkjbi-1` | `78gB0I-AgeketshrQ1jP-68` | `(2470,4588)` `78×69` | Extra ElastiCache icon |

## Egress, Networking & Observability (Bottom of Cloud Platform)

| Cell ID | Parent | Abs `(x, y)` `w×h` | Label / Role |
| --- | --- | --- | --- |
| `oesdlSJaKhZuyrLtqQ-U-39` | `78gB0I-AgeketshrQ1jP-73` | `(875,4860)` `200×140` | Public subnets (3) |
| `oesdlSJaKhZuyrLtqQ-U-40` | `78gB0I-AgeketshrQ1jP-70` | `(935,4884)` `78×78` | NAT Gateway |
| `oesdlSJaKhZuyrLtqQ-U-46` | `78gB0I-AgeketshrQ1jP-71` | `(935,5180)` `78×78` | Internet Gateway |
| `oesdlSJaKhZuyrLtqQ-U-44` | `78gB0I-AgeketshrQ1jP-68` | `(1187,5040)` `78×78` | Transit Gateway Attachment |
| `PVIlh16mk6s07n4i5Msp-25` | `78gB0I-AgeketshrQ1jP-71` | `(1187,5195)` `78×78` | Transit Gateway |
| `oesdlSJaKhZuyrLtqQ-U-36` | `78gB0I-AgeketshrQ1jP-71` | `(1375,5190)` `78×78` | AWS Secrets Manager |
| `PVIlh16mk6s07n4i5Msp-18,21` | `78gB0I-AgeketshrQ1jP-71` | `(1475/1565,5190)` | Prometheus & Grafana (`nhuxWi-TXM0LmAdfv8k9-3` label `App metrics`) |
| `PVIlh16mk6s07n4i5Msp-23,24` | `78gB0I-AgeketshrQ1jP-71` | `(1709/1799,5190)` | ElasticSearch & Kibana (`PVIlh16mk6s07n4i5Msp-20` label `App logs`) |

## External Icon Bank & Allow List (Left Side)

Remove unused icons and the `oesdlSJaKhZuyrLtqQ-U-5` (`Use Below Images if you need`) header before finishing.

| Cell ID | Parent | Abs `(x, y)` `w×h` | Notes |
| --- | --- | --- | --- |
| `oesdlSJaKhZuyrLtqQ-U-3` | `78gB0I-AgeketshrQ1jP-68` | `(-1060,4880)` `190×80` | **Microsoft Entra ID** — the embedded PNG already contains the "Microsoft Entra ID" text; leave `value=""` or place a subtle sub-label only. |
| `oesdlSJaKhZuyrLtqQ-U-4` | `78gB0I-AgeketshrQ1jP-68` | `(-1050,4970)` `194×39` | **GOV.UK Notify** — embedded PNG already contains the logo text. |
| `nhuxWi-TXM0LmAdfv8k9-1` | `78gB0I-AgeketshrQ1jP-70` | `(-755,4830)` `160×90` | **Slack** — embedded PNG already contains the logo text. |
| `oesdlSJaKhZuyrLtqQ-U-2` | `78gB0I-AgeketshrQ1jP-68` | `(-735.5,4930)` `120×60` | Generic external service box |
| `UMjhP1mE6FeDZN21ufX9-3` | `78gB0I-AgeketshrQ1jP-70` | `(-380,4890)` `79.5×54` | Egress `internet` cloud |
| `sY6PpUHqOSmfk33W__ZP-7,8` | `78gB0I-AgeketshrQ1jP-68` | `(-830,5260)` `214×80` | LAA IP Allow List box & GitHub URL |

## Optional Lower Zones (Remove When Not Used)

If the system does not integrate with Modernisation Platform or Landing Zone Workspaces, remove these containers, their child cells, and any edges referencing them (then shrink `uiNeFE-CNM2AeCyciYuT-72` canvas height accordingly):

- **Modernisation Platform (ECS example, left):** `oesdlSJaKhZuyrLtqQ-U-53` and children `-54..-71`.
- **Modernisation Platform (Oracle DB / MP APP, centre):** `uiNeFE-CNM2AeCyciYuT-57..62`, `PVIlh16mk6s07n4i5Msp-2,29,30,32`, `oesdlSJaKhZuyrLtqQ-U-49`.
- **Landing Zone AWS Account (right):** `sY6PpUHqOSmfk33W__ZP-24,25,28,29,30`.
