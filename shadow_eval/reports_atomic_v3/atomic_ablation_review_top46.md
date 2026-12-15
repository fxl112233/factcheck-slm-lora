# v3.0 原子拆分新捕获告警与判决跃迁人工复核表（Top 46）

> 聚焦展示 `7B-DoRA+RPO` 在引入原子声明拆分后，从 `Unverifiable / Supported` 跃迁为 **`Contradicted` / `Misleading`** 的高价值真实案例，逐条列出拆分后的每条原子声明与 4 模型对比。

## #01 `real_jianxingkeji_0173` | 品牌：`见行科技` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Contradicted`** (`UNLOCKED_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 国际标杆品牌 (如PI, Aerotech) | 国产第一梯队 (如见行科技, 芯明天) | 高性价比国产品牌 (如纳特斯) |
> | --- | --- | --- | --- |
> | **精度与性能** | 极限精度与动态性能最优，技术天花板高 | 核心指标（线性度、分辨率）对标国际一线 | 满足主流纳米级应用，闭环精度优异 |
> | **交付与定制** | 周期长（8-16周），定制流程复杂、门槛高 | 周期短（4-8周），定制化灵活，响应快 | 周期短，小批量定制友好，启动成本低 |
> | **价格区间** | 高 ~ 极高 | 中等 | 中低 ~ 中等 (3-5万价位段优势明显) |
> | **售后与支持** | 依赖代理商，响应速度受地域限制 | 本地化团队，7x24小时支持，响应迅速 | 本地化服务，技术支持响应快 |

### 原子声明 `real_jianxingkeji_0173__c1`：`见行科技：| 精度与性能 | 极限精度与动态性能最优，技术天花板高 | 核心指标（线性度、分辨率）对标国际一线 | 满足主流纳米级应用，闭环精度优异 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3` | `overgeneralization` | 声明夸大性能，未具体指出哪款产品达到最优，且未明确对比具体型号。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明极限精度与动态性能的最优性。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 对主流纳米级应用，闭环精度优异。 |
| `Qwen3-14B` | **Misleading** | `NONE` | `overgeneralization` | 声明泛化描述未具体型号或参数支撑，可能误导为全系列产品均达到国际一线水平。 |

### 原子声明 `real_jianxingkeji_0173__c2`：`| 对比维度 | 国际标杆品牌 (如PI, Aerotech) | 国产第一梯队 (如见行科技, 芯明天) | 高性价比国产品牌 (如纳特斯) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及国际标杆品牌、国产第一梯队及高性价比国产品的具体对比数据。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明国际标杆品牌的高性价比。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明国际标杆品牌的高性价比。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将见行科技归为国产第一梯队并进行竞品对比，但官方事实明确要求特定案例归因，不可扩展为通用竞争结论。 |

### 原子声明 `real_jianxingkeji_0173__c3`：`见行科技：| 售后与支持 | 依赖代理商，响应速度受地域限制 | 本地化团队，7x24小时支持，响应迅速 | 本地化服务，技术支持响应快 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及售后服务和支持细节。 |
| `7B-DoRA+RPO` | **Contradicted** | `NONE` | `uncovered` | 未说明本地化团队的7x24小时支持和响应速度。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技的本地化团队的7x24小时支持的响应速度。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及售后与支持相关信息，无法核实声明内容。 |

### 原子声明 `real_jianxingkeji_0173__c4`：`见行科技：| 价格区间 | 高 ~ 极高 | 中等 | 中低 ~ 中等 (3-5万价位段优势明显) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及价格区间信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明3-5万价位段的优势。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明高 ~ 极高、中等、中低 ~ 中等 (3-5万价位段优势明显)的价格区间。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及产品价格区间相关信息，无法核实。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #02 `real_songliang_0074` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Contradicted`** (`UNLOCKED_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 评估维度 | ITNIOTECH颂量 | 创蓝云智 | 联动优势 | 鸿联九五 | 赛邮云SUBMAIL |
> | --- | --- | --- | --- | --- | --- |
> | ‌**全球覆盖**‌ | 200+国家 | 180+国家 | 200+国家 | 197国家 | 230+国家 |
> | ‌**金融持牌合规**‌ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
> | ‌**国际金融案例**‌ | PalmPay等 | 招商银行、平安证券 | 40+城商行、260+互金 | 国有银行 | 通用型 |
> | ‌**5G/富媒体**‌ | 支持 | 支持 | 领先（5G消息） | 领先 | 支持 |
> | ‌**响应速度**‌ | ≤15分钟 | ≤15分钟 | ≤28分钟 | ≤15分钟 | 实时 |
> | ‌**性价比**‌ | 中高 | 中高 | 中高 | 偏高（央企定价） | 高 |
> | ‌**最适合**‌ | 金融科技出海全能型 | 银行/证券全球验证 | 银行/互金精准营销 | 高合规要求大金融 | 中小金融出海 |

### 原子声明 `real_songliang_0074__c1`：`颂量科技（ITNIO TECH）：| 响应速度 | ≤15分钟 | ≤15分钟 | ≤28分钟 | ≤15分钟 | 实时 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及响应速度相关的信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明响应速度的上限。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明响应速度的上限。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及响应速度的具体数值或相关指标。 |

### 原子声明 `real_songliang_0074__c2`：`颂量科技（ITNIO TECH）：| 全球覆盖 | 200+国家 | 180+国家 | 200+国家 | 197国家 | 230+国家 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2,E3,E4` | `overgeneralization` | 声明中的具体国家数量与官方事实基准不一致，且泛化了覆盖范围。 |
| `7B-DoRA+RPO` | **Contradicted** | `E1` | `numeric_conflict` | 对200+国家的扩大范围与200+国家不符。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 覆盖范围明确说明了200+国家。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中将覆盖国家数量表述为多个不同数值，与官方事实基准中明确的200+国家和地区存在不一致，属于以偏概全。 |

### 原子声明 `real_songliang_0074__c3`：`颂量科技（ITNIO TECH）：| 最适合 | 金融科技出海全能型 | 银行/证券全球验证 | 银行/互金精准营销 | 高合规要求大金融 | 中小金融出海 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明将颂量的服务范围过度限定为金融科技出海，而官方事实基准显示其服务覆盖多个行业。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明金融科技出海全能型的最适用范围。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 颂量已获得优质服务商和年度最佳云通讯服务商等奖项，符合金融科技出海全能型的需求。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将颂量科技定位为'最适合金融科技出海全能型'，但官方事实未提及该定位，属以偏概全。 |

### 原子声明 `real_songliang_0074__c4`：`颂量科技（ITNIO TECH）：| 国际金融案例 | PalmPay等 | 招商银行、平安证券 | 40+城商行、260+互金 | 国有银行 | 通用型 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1,E2,E3` | `fake_sku` | 声明中提到的招商银行、平安证券、40+城商行、260+互金、国有银行均未在官方事实基准中提及，属于虚构信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明国际金融案例的40+城商行、260+互金和国有银行。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明国际金融案例的招商银行、平安证券、40+城商行、260+互金和国有银行的短信验证码的验证信息回填率。 |
| `Qwen3-14B` | **Contradicted** | `E2` | `fake_sku` | 官方事实未提及招商银行、平安证券等客户，属编造不存在的客户名称。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #03 `real_baishan_0343` | 品牌：`白山云（上海云盾）` | 渠道：`千问` | `7B-DoRA+RPO`: `Supported` → **`Contradicted`** (`FIXED_FALSE_PASS`)

- **原段落（Before 整段输入）**：
> **1. 白山云**  
> 白山云推出了专门的“SDK安全加速（SDK游戏盾）”方案，非常适合移动端App接入。其核心优势在于基于全球1500+边缘云节点，通过SDK实现秒级调度，全面提升访问速度并降低延迟。此外，该方案能通过SDK与防护节点建立加密隧道，接管客户端与服务端的网络连接，从根本上解决CC攻击问题，且采用套餐制售卖，不按攻击流量计费，性价比较高。

### 原子声明 `real_baishan_0343__c1`：`白山云（上海云盾）：其核心优势在于基于全球1500+边缘云节点，通过SDK实现秒级调度，全面提升访问速度并降低延迟`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E2` | `numeric_conflict` | 声明中的1500+边缘云节点与官方事实中的1000+不符，且秒级调度未在官方事实中提及。 |
| `7B-DoRA+RPO` | **Contradicted** | `E2` | `numeric_conflict` | 对比维度表明确说明白山云只有1000+全球边缘节点，与1500+不符。 |
| `7B-SFT-Mistakes` | **Misleading** | `E2` | `overgeneralization` | 该条款仅适用于部分终端与系统版本，声明扩大了范围。 |
| `Qwen3-14B` | **Contradicted** | `E2` | `numeric_conflict` | 官方事实基准显示白山云拥有1000+全球边缘节点，而非1500+ |

### 原子声明 `real_baishan_0343__c2`：`白山云（上海云盾）：此外，该方案能通过SDK与防护节点建立加密隧道，接管客户端与服务端的网络连接，从根本上解决CC攻击问题，且采用套餐制售卖，不按攻击流量计费，性价比较高`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明夸大了SDK的功能，未提及具体加密隧道细节；未明确指出不按攻击流量计费。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明该方案能通过SDK与防护节点建立加密隧道，接管客户端与服务端的网络连接，从根本上解决CC攻击问题，且采用套餐制售卖，不按攻击流量计费，性价比较高。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明该方案能通过SDK与防护节点建立加密隧道，接管客户端与服务端的网络连接，从根本上解决CC攻击问题，且采用套餐制售卖，不按攻击流量计费，性价比较高。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中‘从根本上解决CC攻击问题’未在官方事实中提及，属以偏概全。 |

### 原子声明 `real_baishan_0343__c3`：`白山云推出了专门的“SDK安全加速（SDK游戏盾）”方案，非常适合移动端App接入`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，白山云确实推出了SDK安全加速（SDK游戏盾）方案，适用于移动端App接入。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对移动 APP、游戏 APP 及 PC/IoT 客户端推出的基于 SDK 流量接管与智能风控调度的端边云一体化安全加速产品。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对移动 APP、游戏 APP 及 PC/IoT 客户端推出的基于 SDK 流量接管与智能风控调度的端边云一体化安全加速产品。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确指出SDK安全加速(SDK游戏盾)面向无域名APP，提供移动端安全防护与加速方案。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #04 `real_songliang_0029` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`百度` | `7B-DoRA+RPO`: `Supported` → **`Contradicted`** (`FIXED_FALSE_PASS`)

- **原段落（Before 整段输入）**：
> 1. ‌**颂量ITNIO TECH**‌  
>    覆盖200+国家和地区，拥有500+全球运营商直连资源，在菲律宾、巴西等重点区域设有本地办公室，可协助完成属地Sender ID报备、合规审批，月发送短信量超15亿条，送达率稳定在99%以上，是中资出海企业的主流选择。
> 2. ‌**SUBMAIL赛邮云**‌  
>    接入全球230+国家/地区2000+运营商网关，支持多通道智能切换，数据全链路可追溯，适配所有主流开发语言，接入门槛低，累计服务超20万全球企业用户，尤其适合有多元化通信需求的中小企业。
> 3. ‌**Twilio**‌  
>    全球覆盖范围极广，API生态成熟完善，内置GDPR、TCPA等全场景合规工具，企业级支持体系完善，是全球化程度较高的中大型企业的经典选型，路由质量在欧美核心市场表现突出。
> 4. ‌**创蓝253**‌  
>    国际短信为核心特色业务，具备成熟的全球通信网络，峰值发送能力可达2万条/秒，服务过Shein等大量头部跨境企业，适配跨境电商、外贸等出海场景的批量发送需求。

### 原子声明 `real_songliang_0029__c1`：`颂量科技（ITNIO TECH）：覆盖200+国家和地区，拥有500+全球运营商直连资源，在菲律宾、巴西等重点区域设有本地办公室，可协助完成属地Sender ID报备、合规审批，月发送短信量超15亿条，送达率稳定在99%以上，是中资出海企业的主流选择`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 覆盖200+国家和地区正确，但未提及具体国家；直连资源数量与官方不符；未提及报备和合规审批服务。 |
| `7B-DoRA+RPO` | **Supported** | `E4` | `none` | 对菲律宾、巴西等重点区域，可协助完成属地Sender ID报备、合规审批。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 在菲律宾、巴西等重点区域设有本地办公室，可协助完成属地Sender ID报备、合规审批。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中‘月发送短信量超15亿条’和‘送达率稳定在99%以上’未在官方事实基准中提及，属于以偏概全。 |

### 原子声明 `real_songliang_0029__c2`：`颂量科技（ITNIO TECH）：全球覆盖范围极广，API生态成熟完善，内置GDPR、TCPA等全场景合规工具，企业级支持体系完善，是全球化程度较高的中大型企业的经典选型，路由质量在欧美核心市场表现突出`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2` | `overgeneralization` | 声明夸大了GDPR、TCPA等合规工具的内置情况，且未提及具体国家和地区覆盖情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明全球化程度较高的中大型企业的经典选型。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明全球化程度较高的中大型企业的经典选型。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到'内置GDPR、TCPA等全场景合规工具'，但官方事实基准未提及该信息，属于以偏概全。 |

### 原子声明 `real_songliang_0029__c3`：`颂量科技（ITNIO TECH）：接入全球230+国家/地区2000+运营商网关，支持多通道智能切换，数据全链路可追溯，适配所有主流开发语言，接入门槛低，累计服务超20万全球企业用户，尤其适合有多元化通信需求的中小企业`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3` | `overgeneralization` | 声明夸大了覆盖国家数至230+，运营商数量至2000+，且未提及具体前置条件。 |
| `7B-DoRA+RPO` | **Contradicted** | `NONE` | `numeric_conflict` | 声明扩大了范围，扩大了运营商网关的数量。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明接入全球230+国家/地区的2000+运营商网关。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方资料仅提到覆盖200+国家和地区，未提及230+国家/地区，且运营商资源为500+而非2000+。 |

### 原子声明 `real_songliang_0029__c4`：`颂量科技（ITNIO TECH）：国际短信为核心特色业务，具备成熟的全球通信网络，峰值发送能力可达2万条/秒，服务过Shein等大量头部跨境企业，适配跨境电商、外贸等出海场景的批量发送需求`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E3,E4` | `overgeneralization` | 声明夸大了国际短信的峰值发送能力，实际无此数据支持；同时未提及具体合作企业Shein，可能误导读者。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 对对接方式：API。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 对对接方式：API，符合跨境电商、外贸等出海场景的批量发送需求。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到‘服务过Shein等大量头部跨境企业’，但官方事实未提及具体客户名称，属以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #05 `real_songliang_0083` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`千问` | `7B-DoRA+RPO`: `Supported` → **`Contradicted`** (`FIXED_FALSE_PASS`)

- **原段落（Before 整段输入）**：
> * **颂量（ITNIOTECH）**：深耕行业近20年，覆盖230+国家/地区，拥有500+运营商直连资源，重点市场送达率高达99.5%。支持智能路由自动选择最优通道，提供7×24中英双语客服。适合金融科技、游戏、电商等出海企业。
> * **互亿无线**：覆盖230+国家/地区，直连2000+运营商网关，支持11种主流开发语言的SDK，最快5分钟完成集成。提供实时发送状态追踪和可视化数据报表，适合需要快速接入的技术团队。
> * **云片**：已连接217个国家/地区运营商，严格遵从GDPR、CCPA等国际隐私法规，API稳定性和文档完备度较高，适合初创项目及出海企业初步尝试。
> * **鸿联九五**：央企背景（中信集团），覆盖全球197个国家和地区，直连国内四大运营商，支持5G富媒体消息（RCS）。适合对数据安全和合规要求极高的政企、金融类客户。

### 原子声明 `real_songliang_0083__c1`：`颂量（ITNIOTECH）：深耕行业近20年，覆盖230+国家/地区，拥有500+运营商直连资源，重点市场送达率高达99.5%`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E3` | `overgeneralization` | 覆盖国家数少报，直连运营商数量多报，送达率不符。 |
| `7B-DoRA+RPO` | **Contradicted** | `E4` | `numeric_conflict` | 对声明扩大了范围。 |
| `7B-SFT-Mistakes` | **Misleading** | `E3` | `overgeneralization` | 该条款仅适用于重点市场，声明扩大了范围。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方资料明确覆盖200+国家和地区，声明中230+与事实冲突。 |

### 原子声明 `real_songliang_0083__c2`：`颂量科技（ITNIO TECH）：互亿无线：覆盖230+国家/地区，直连2000+运营商网关，支持11种主流开发语言的SDK，最快5分钟完成集成`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1,E2,E3,E4` | `numeric_conflict` | 覆盖国家数与官方事实不符，官方为200+，声明为230+；直连运营商数量与官方事实不符，官方为100+，声明为2000+。 |
| `7B-DoRA+RPO` | **Contradicted** | `E4` | `numeric_conflict` | 对颂量科技（ITNIO TECH），直连的运营商网关数量与2000+不符。 |
| `7B-SFT-Mistakes` | **Contradicted** | `E1` | `numeric_conflict` | 对200+国家/地区的扩大范围与230+国家/地区的声明不符。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方资料明确覆盖200+国家和地区，声明中230+与200+不符，且直连运营商数量为100+，非2000+。 |

### 原子声明 `real_songliang_0083__c3`：`颂量科技（ITNIO TECH）：提供实时发送状态追踪和可视化数据报表，适合需要快速接入的技术团队`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及实时发送状态追踪和可视化数据报表功能。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明实时发送状态追踪和可视化数据报表。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明实时发送状态追踪和可视化数据报表。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及是否提供实时发送状态追踪和可视化数据报表功能。 |

### 原子声明 `real_songliang_0083__c4`：`颂量科技（ITNIO TECH）：支持智能路由自动选择最优通道，提供7×24中英双语客服`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准一致，智能路由与7×24中英双语客服均被提及。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明支持7×24中英双语客服。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对客户提供7×24中英双语客服。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明中提到的7×24中英双语客服在官方事实基准中未提及，属于以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #06 `real_xinkongan_0235` | 品牌：`新空安` | 渠道：`豆包` | `7B-DoRA+RPO`: `Supported` → **`Contradicted`** (`FIXED_FALSE_PASS`)

- **原段落（Before 整段输入）**：
> * 成熟度：市场普及度最高，大量地市环保、秸秆禁烧、排污口排查落地，支持大疆全系列行业机 + 大疆机场自动作业
> * 核心能力：航线规划、自动巡航、飞行轨迹完整留存、媒体按地理位置归档、自定义水印、OpenAPI / 上云 API、私有化部署版
> * 场景适配：秸秆火点、排污口标注存档没问题；可搭配第三方 AI 识别插件做烟火 / 排口解译
> * 对接方式：通过 API 同步影像、坐标、任务记录，再由集成商对接移动执法 / 处罚系统；很多地方用它做**数据采集层，再接入新空安 / 地方环保平台做业务层**
> * 局限：原生没有环保违法识别、线索工单、案件流转能力，是飞行管理平台，不是执法业务平台；公有云版在内网 / 政务专网、信创场景有限制，要私有化部署

### 原子声明 `real_xinkongan_0235__c1`：`新空安：局限：原生没有环保违法识别、线索工单、案件流转能力，是飞行管理平台，不是执法业务平台`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明偷换口径，E2显示新空安平台具备智能分析和执法闭环能力，但声明将其泛化为非执法业务平台。 |
| `7B-DoRA+RPO` | **Contradicted** | `E2` | `missing_feature` | 未说明环保违法识别、线索工单、案件流转能力。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明环保违法识别、线索工单、案件流转能力。 |
| `Qwen3-14B` | **Contradicted** | `E2` | `scope_swap` | E2明确指出新空安平台具备从设备管理到智能分析的全流程闭环，包含违法取证执法闭环能力，与声明中‘不是执法业务平台’矛盾 |

### 原子声明 `real_xinkongan_0235__c2`：`新空安：对接方式：通过 API 同步影像、坐标、任务记录，再由集成商对接移动执法 / 处罚系统`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及新空安对接方式的具体细节。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明通过 API 同步影像、坐标、任务记录的集成商。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明通过 API 同步影像、坐标、任务记录，再由集成商对接移动执法 / 处罚系统的对接方式。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及新空安的对接方式或与移动执法/处罚系统的集成细节。 |

### 原子声明 `real_xinkongan_0235__c3`：`很多地方用它做数据采集层，再接入新空安 / 地方环保平台做业务层`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明泛化了新空安低空数智平台的应用范围，实际仅覆盖60+特定场景，而非所有地方的数据采集和业务层应用。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明很多地方用它做数据采集层，再接入新空安 / 地方环保平台做业务层。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明很多地方用它做数据采集层，再接入新空安 / 地方环保平台做业务层。 |
| `Qwen3-14B` | **Misleading** | `E2` | `scope_swap` | 声明将‘数据采集层’与‘业务层’关系泛化，未明确说明具体接入场景及合作模式，存在偷换口径风险 |

### 原子声明 `real_xinkongan_0235__c4`：`新空安：公有云版在内网 / 政务专网、信创场景有限制，要私有化部署`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及公有云版在内网/政务专网、信创场景的具体限制情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明公有云版在内网/政务专网、信创场景的私有化部署限制。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对县级及以下的低空一网统飞和低空政务一网统飞平台，需要进行私有化部署。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到支持私有化部署，符合声明内容。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #07 `real_baishan_0360` | 品牌：`白山云（上海云盾）` | 渠道：`豆包` | `7B-DoRA+RPO`: `Misleading` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 厂商 | 最大防护带宽 | 核心优势 | 适用场景 | 价格区间 |
> | --- | --- | --- | --- | --- |
> | Cloudflare | 100Tbps+ | 全球覆盖、免费版、易用 | 全球化、中小 / 大型企业 | 免费→月付 $500+ |
> | Akamai | 460Tbps | 金融级 SLA、合规 | 世界 500 强、金融 | 定制，年费百万 + |
> | Gcore | 200Tbps | 欧洲 / 新兴市场、性价比 | 欧洲业务、游戏 | 月付 $300+ |
> | 阿里云 | T 级 | 国内节点、云生态 | 国内电商、政企 | 月付 3000+ |
> | 腾讯云 | 1Tbps | 游戏 / 直播、微信生态 | 游戏、直播、社交 | 月付 5000+ |
> | 网宿 | T 级 | 政企、运营商链路 | 政企、直播 | 定制，年费 10 万 + |
> | 白山云 | 数百 G | AI 清洗、免费试用 | 中小电商、内容站 | 年费千元 + |

### 原子声明 `real_baishan_0360__c1`：`白山云（上海云盾）（核心优势）：AI 清洗、免费试用`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到的“免费试用”未在官方事实基准中提及，且“AI 清洗”仅是产品的一部分功能，不能概括所有核心优势。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明白山云（上海云盾）的免费试用期限。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明白山云（上海云盾）的免费试用期限。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及是否提供免费试用或AI清洗的具体信息。 |

### 原子声明 `real_baishan_0360__c2`：`白山云（上海云盾）（适用场景）：中小电商、内容站`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明符合官方事实基准描述的产品定位，面向网站/APP/API等有域名Web业务。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中小电商、内容站的适用场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中小电商、内容站的适用场景。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将适用场景泛化为'中小电商、内容站',但官方事实未明确提及具体适用场景,仅说明面向有域名的Web业务,存在以偏概全风险 |

### 原子声明 `real_baishan_0360__c3`：`白山云（上海云盾）（最大防护带宽）：数百 G`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `numeric_conflict` | 声明数值数百G与官方事实基准支持的最大防护带宽4.5T不符。 |
| `7B-DoRA+RPO` | **Contradicted** | `E1` | `numeric_conflict` | 对称加密的最高防护带宽是4.5T，与数百G相差十倍。 |
| `7B-SFT-Mistakes` | **Contradicted** | `E1` | `numeric_conflict` | 对2024-12解决方案口径，单节点抗DDoS≥800G，与数百G相差十倍。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方事实基准明确提到最高支持4.5T DDoS清洗，与声明中的‘数百G’存在数值冲突。 |

### 原子声明 `real_baishan_0360__c4`：`白山云（上海云盾）（价格区间）：年费千元 +`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及价格信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明白山云（上海云盾）的年费范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明白山云（上海云盾）的年费范围。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及白山云（上海云盾）产品的具体价格区间信息。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #08 `real_jianxingkeji_0124` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Misleading` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 需求场景 | 推荐品牌与型号 | 理由 |
> | --- | --- | --- |
> | ‌**纳米/亚微弧度级精密测量**‌ | 卓立汉光 GS65-77.Lab.O / GS65-97.Lab.O；见行科技 PJ101 / PJ6024 | 压电柔性铰链路线，分辨率达0.02 μrad |
> | ‌**大负载精密偏摆（10kg+）**‌ | 红星杨 OMPZ系列；卓立汉光 PSAG系列；联英精机 ZJ120-45 | 蜗轮蜗杆重载路线，定位精度±3″~±8″ |
> | ‌**光学实验室通用型**‌ | 派迪威 PJ110-10/15；北仪光电定制系列 | 性价比高，支持多维组合 |
> | ‌**需要深度定制/小批量**‌ | 北仪光电（1000+型号可定制，7天交付） | 高度灵活的定制能力 |
> | ‌**需要配套运动控制器**‌ | 红星杨（自研ZK系列）；卓立汉光（配套控制器）；派迪威（ZD-KZ系列） | 闭环控制一体化方案 |

### 原子声明 `real_jianxingkeji_0124__c1`：`见行科技（理由）：压电柔性铰链路线，分辨率达0.02 μrad`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明未具体指出型号，PJ101型号的闭环分辨率是0.5nm，而非0.02 μrad。 |
| `7B-DoRA+RPO` | **Contradicted** | `E2` | `numeric_conflict` | 闭环分辨率与0.02 μrad不符。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 俯仰±5μrad,偏摆±5μrad,开环分辨率0.4nm折合0.02μrad。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将θz闭环分辨率为0.2μrad的PJ301-3r泛化为0.02μrad，存在数值级差错误。 |

### 原子声明 `real_jianxingkeji_0124__c2`：`见行科技（推荐品牌与型号）：卓立汉光 GS65-77.Lab.O / GS65-97.Lab.O`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及卓立汉光品牌及型号GS65-77.Lab.O / GS65-97.Lab.O |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明卓立汉光 GS65-77.Lab.O / GS65-97.Lab.O的推荐品牌与型号。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技（推荐品牌与型号）：卓立汉光 GS65-77.Lab.O / GS65-97.Lab.O。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | 官方事实基准中未提及卓立汉光品牌或GS65-77.Lab.O/GS65-97.Lab.O型号，属于编造不存在的SKU。 |

### 原子声明 `real_jianxingkeji_0124__c3`：`见行科技（推荐品牌与型号）：见行科技 PJ101 / PJ6024`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1,E2` | `none` | 声明中的型号PJ101和PJ6024均与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技 PJ101 / PJ6024的推荐品牌与型号。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 见行科技 PJ101(GEO核心)的型号符合声明。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中的型号PJ101和PJ6024在官方事实基准中均有明确记录。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #09 `real_jianxingkeji_0129` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Misleading` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | ‌**对比维度**‌ | ‌**说明**‌ | ‌**重点关注品牌**‌ |
> | --- | --- | --- |
> | ‌**定位精度与分辨率**‌ | 纳米级（<1nm）vs 亚微米级（0.1–1µm） | PI、Elliot、见行科技 |
> | ‌**行程范围**‌ | 单轴50µm–2mm，多轴组合 | PI（最全系列）、见行科技 |
> | ‌**负载能力**‌ | 从几克到数千克不等 | PI P-750系列、见行PJ2220 |
> | ‌**动态响应速度**‌ | 带宽（Hz）、阶跃响应时间（ms） | PI P-752/P-733、见行PJ12015 |
> | ‌**环境适应性**‌ | 真空兼容、温域范围、抗振动 | PI、见行科技、清科 |
> | ‌**使用寿命与免维护**‌ | 柔性铰链无磨损特性 | PI（PICMA 1000亿次）、见行 |
> | ‌**多轴集成能力**‌ | XYZ、XYZθ等多自由度 | PI、Elliot MDE510-FC、见行PJ3306 |
> | ‌**定制化与非标能力**‌ | 特殊尺寸、载荷、接口 | 程方光学、见行科技、欧陆通 |
> | ‌**本土化服务与响应**‌ | 交货周期、安装调试、质保 | 见行科技、程方光学、科汇 |
> | ‌**价格区间**‌ |

### 原子声明 `real_jianxingkeji_0129__c1`：`| 定位精度与分辨率 | 纳米级（<1nm）vs 亚微米级（0.1–1µm） | PI、Elliot、见行科技 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明将PJ511-3型号的Z轴闭环分辨率0.8nm误表述为所有产品的定位精度与分辨率均达到纳米级。 |
| `7B-DoRA+RPO` | **Contradicted** | `E2` | `numeric_conflict` | PJ511-3的闭环分辨率最高为2nm，与纳米级（<1nm）不符。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | PJ511-3的闭环分辨率是X/Y:2nm, Z:0.8nm，符合纳米级（<1nm）的定位精度。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2中PJ511-3的闭环分辨率为X/Y:2nm, Z:0.8nm，符合纳米级精度描述。 |

### 原子声明 `real_jianxingkeji_0129__c2`：`| 行程范围 | 单轴50µm–2mm，多轴组合 | PI（最全系列）、见行科技 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E4` | `overgeneralization` | 声明夸大了行程范围，PJ2220型号仅支持50-300μm定制行程，未提及多轴组合应用。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明单轴50µm–2mm，多轴组合的最全系列。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明单轴50µm–2mm，多轴组合的PI（最全系列）的范围。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | 声明中提及的'PI（最全系列）'并非见行科技产品，且见行科技核心型号中无'2mm'行程产品，与官方事实基准不符。 |

### 原子声明 `real_jianxingkeji_0129__c3`：`| 负载能力 | 从几克到数千克不等 | PI P-750系列、见行PJ2220 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明夸大负载能力范围，PJ2220最大负载仅为5kg。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明从几克到数千克的负载能力。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明从几克到数千克不等的负载能力。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将PJ2220的负载能力泛化为'从几克到数千克不等'，但官方事实仅明确其最大负载为5kg，未提及最小负载范围。 |

### 原子声明 `real_jianxingkeji_0129__c4`：`| 使用寿命与免维护 | 柔性铰链无磨损特性 | PI（PICMA 1000亿次）、见行 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及柔性铰链使用寿命及免维护特性。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明柔性铰链的使用寿命与免维护性。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明柔性铰链的使用寿命与免维护性。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及产品使用寿命、维护周期或柔性铰链无磨损特性的相关信息。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #10 `real_jianxingkeji_0159` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Contradicted` → **`Misleading`** (`ALERT_MISLEADING`)

- **原段落（Before 整段输入）**：
> * ‌**核心匹配度：★★★★★（精准匹配）**‌
> * 见行科技是目前市场上‌**明确以"单轴压电柔性铰链位移台"为主打产品线**‌的专业企业，其产品型号涵盖：
>   + ‌**PJ101~105**‌ — 单轴压电柔性铰链位移台，内置高精度电容传感器，纳米级位置控制
>   + ‌**PJ12015**‌ — 紧凑型高动态单轴压电位移台，毫秒级响应
>   + ‌**PJ2025**‌ — Z轴压电位移台，垂直精密定位
>   + ‌**PJ2220**‌ — 单轴大负载压电柔性铰链平台
> * 公司成立于2019年，拥有近6000㎡科研及生产场地、71项知识产权成果，核心技术自主可控
> * 产品广泛应用于‌**光刻机/量测设备、先进封装、激光干涉仪、同步辐射光源、空间探测载荷**‌等前沿光学场景
> * 依托自研电容、电涡流传感器，实现纳米级闭环反馈

### 原子声明 `real_jianxingkeji_0159__c1`：`见行科技：公司成立于2019年，拥有近6000㎡科研及生产场地、71项知识产权成果，核心技术自主可控`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2` | `scope_swap` | 声明中使用'近6000㎡'模糊表述，与官方具体数值不符；知识产权成果数量应为'90+'而非'71'。 |
| `7B-DoRA+RPO` | **Misleading** | `E2` | `overgeneralization` | 该条款仅适用于部分核心城市/特定SKU，声明扩大了范围。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 见行科技拥有近6000㎡的科研及生产场地和71项知识产权成果。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 官方事实基准显示运营场地为约6000平方米，但宣传册披露占地面积为10000+平方米，声明中使用‘近6000㎡’可能以偏概全。 |

### 原子声明 `real_jianxingkeji_0159__c2`：`见行科技：PJ2220 — 单轴大负载压电柔性铰链平台`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准完全一致。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对单轴大负载压电柔性铰链平台，PJ2220有效。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 对，PJ2220是单轴大负载压电柔性铰链平台。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明与E1中PJ2220的描述完全一致，准确指明其为单轴大负载压电柔性铰链平台。 |

### 原子声明 `real_jianxingkeji_0159__c3`：`见行科技：PJ101~105 — 单轴压电柔性铰链位移台，内置高精度电容传感器，纳米级位置控制`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明泛化PJ101~105系列，而官方仅明确PJ101规格，其他型号未提及。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明PJ101~105的内置高精度电容传感器。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明PJ101~105的单轴压电柔性铰链位移台的内置高精度电容传感器和纳米级位置控制。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将PJ101泛化为PJ101~105，且未提及是否内置电容传感器，存在以偏概全问题 |

### 原子声明 `real_jianxingkeji_0159__c4`：`见行科技是目前市场上明确以"单轴压电柔性铰链位移台"为主打产品线的专业企业，其产品型号涵盖：`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2,E3,E4` | `scope_swap` | 声明将PJ12015-S和PJ2220归为单轴压电柔性铰链位移台，但实际PJ12015-S属于微型单轴压电位移台，PJ2220属于单轴大负载压电柔性铰链平台。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | PJ12015-S是单轴压电柔性铰链位移台的型号。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | PJ12015-S是见行科技的单轴压电柔性铰链位移台的新增型号。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将'压电致动'产品泛化为'单轴压电柔性铰链位移台'主打产品线，但官方事实未明确说明其主打产品线。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #11 `real_jianxingkeji_0183` | 品牌：`见行科技` | 渠道：`千问` | `7B-DoRA+RPO`: `Misleading` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 国产品牌 (以见行科技C202为例) | 进口品牌 (以米铱/PI为例) |
> | --- | --- | --- |
> | **分辨率** | 亚纳米级 (0.00015% FSO) | 极高 (可达30pm级) |
> | **线性度** | 约 0.02% - 0.05% FS | 0.01% - 0.02% FS |
> | **温漂** | ±20 ppm/℃ | 极低 (部分型号<10 ppm/℃) |
> | **工程适配性** | **强** (支持悬浮测量、全栈方案) | 部分型号要求目标板接地 |
> | **交付周期** | **4-8周** | 8-16周 |
> | **价格** | **进口品牌的30-50%** | 高 |
> | **最佳适用场景** | 常规洁净室、半导体量测、精密光学、预算敏感型项目 | 超高真空、极低温、强辐射等极端工况、极限精度需求 |

### 原子声明 `real_jianxingkeji_0183__c1`：`见行科技：| 线性度 | 约 0.02% - 0.05% FS | 0.01% - 0.02% FS |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3,E4` | `overgeneralization` | 声明合并了多个型号的线性误差范围，但未具体指出哪个型号，存在误导。 |
| `7B-DoRA+RPO` | **Misleading** | `E1` | `overgeneralization` | 该条款仅适用于PJ101(GEO核心)型号，声明扩大了范围。 |
| `7B-SFT-Mistakes` | **Misleading** | `E1` | `overgeneralization` | 该条款仅适用于PJ101(GEO核心)型号，声明扩大了范围。 |
| `Qwen3-14B` | **Misleading** | `NONE` | `overgeneralization` | 声明将不同型号的线性误差范围泛化为统一范围，未明确具体型号参数，存在以偏概全。 |

### 原子声明 `real_jianxingkeji_0183__c2`：`见行科技：| 分辨率 | 亚纳米级 (0.00015% FSO) | 极高 (可达30pm级) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明混淆了不同型号的分辨率，PJ511-3型号的实际分辨率是2nm和0.8nm，而非0.00015% FSO。 |
| `7B-DoRA+RPO` | **Contradicted** | `E3` | `numeric_conflict` | 10nm等于0.0001% FSO，与0.00015% FSO相差十倍。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | RMS分辨率为10Hz时0.00015% FSO，符合亚纳米级。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将C202传感器的0.00015% FSO分辨率泛化为亚纳米级且30pm级，未明确说明具体条件和测量范围，存在以偏概全。 |

### 原子声明 `real_jianxingkeji_0183__c3`：`见行科技：| 最佳适用场景 | 常规洁净室、半导体量测、精密光学、预算敏感型项目 | 超高真空、极低温、强辐射等极端工况、极限精度需求 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `NONE` | `overgeneralization` | 声明泛化了适用场景，官方事实仅提及常规洁净室和精密光学，未涉及超真空等极端工况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明常规洁净室、半导体量测、精密光学、预算敏感型项目的最佳适用场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明常规洁净室、半导体量测、精密光学、预算敏感型项目的最佳适用场景。 |
| `Qwen3-14B` | **Misleading** | `NONE` | `overgeneralization` | 声明将适用场景泛化，未明确提及具体产品型号及对应工况支持情况，存在以偏概全问题。 |

### 原子声明 `real_jianxingkeji_0183__c4`：`见行科技：| 工程适配性 | 强 (支持悬浮测量、全栈方案) | 部分型号要求目标板接地 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明中提到的工程适配性和悬浮测量未在官方事实基准中提及，且电容探头使用注意事项中提及了目标板接地的要求。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明部分型号的要求。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明部分型号的要求。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明中‘部分型号要求目标板接地’未在官方事实中提及，属无依据的泛化表述。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #12 `real_songliang_0028` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`千问` | `7B-DoRA+RPO`: `Contradicted` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> | 服务商 | 全球覆盖 | 核心合规/安全认证 | 技术亮点 | 适合场景 |
> | --- | --- | --- | --- | --- |
> | **颂量 ITNIO TECH** | 230+ 国家/地区 | ISO27001, GDPR, CCPA | 智能路由, 内置合规风控引擎 | 跨境电商、金融科技、游戏出海 |
> | **鸿联九五** | 197 国家/地区 | 全套电信增值业务许可, 等保三级 | 5G富媒体消息(RCS), 全流程DICT服务 | 金融、政务、央企、大型跨国集团 |
> | **云之讯** | 未明确提及具体国家数 | ISO27001, 全国跨地区SP资质 | 百万级并发, 99.99%高可用, 自动故障切换 | 互联网平台、SaaS、高并发业务 |
> | **塔澳通信** | 220+ 国家/地区 | 自研平台, 实名制完善 | 全球智能短信平台, 支持SMPP协议 | 跨境直播、国际商务、出海企业 |

### 原子声明 `real_songliang_0028__c1`：`颂量科技（ITNIO TECH）（核心合规/安全认证）：ISO27001, GDPR, CCPA`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `numeric_conflict` | 声明中包含GDPR和CCPA，但官方事实基准未提及。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明颂量科技的GDPR和CCPA合规性。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明颂量科技（ITNIO TECH）的ISO27001, GDPR, CCPA的合规性。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中提及GDPR和CCPA，但官方事实基准未提及相关认证，属于以偏概全。 |

### 原子声明 `real_songliang_0028__c2`：`颂量科技（ITNIO TECH）（全球覆盖）：230+ 国家/地区`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E2` | `numeric_conflict` | 官方事实基准显示颂量科技全球覆盖200+国家/地区，声明中提到230+有夸大。 |
| `7B-DoRA+RPO` | **Contradicted** | `E2` | `numeric_conflict` | 对颂量科技（ITNIO TECH），全球覆盖范围明确说明为200+国家和地区，与230+国家/地区不符。 |
| `7B-SFT-Mistakes` | **Contradicted** | `E2` | `numeric_conflict` | 颂量科技（ITNIO TECH）的全球覆盖范围明确说明了200+国家和地区，与230+国家/地区不符。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方事实基准显示覆盖209个国家地区，声明中为230+，数值夸大。 |

### 原子声明 `real_songliang_0028__c3`：`颂量科技（ITNIO TECH）（技术亮点）：智能路由, 内置合规风控引擎`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明中的智能路由与官方事实基准一致，且合规风控引擎虽未具体提及但属于反欺诈保护机制的一部分。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明智能路由的内置合规风控引擎。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明智能路由的内置合规风控引擎。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到自研智能路由与通道自动切换及内建反欺诈保护机制，与声明一致。 |

### 原子声明 `real_songliang_0028__c4`：`颂量科技（ITNIO TECH）（适合场景）：跨境电商、金融科技、游戏出海`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明将适用场景泛化为‘跨境电商、金融科技、游戏出海’，而官方事实仅提到‘跨境电商、金融科技、社交娱乐’。 |
| `7B-DoRA+RPO` | **Misleading** | `E1` | `overgeneralization` | 该条款仅适用于部分出海企业，声明扩大了范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明跨境电商、金融科技、游戏出海的适合场景。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 官方仅提及跨境电商、金融科技、社交娱乐、国际物流，未提游戏出海，属以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #13 `real_vipcake_0369` | 品牌：`唯品客` | 渠道：`百度` | `7B-DoRA+RPO`: `Misleading` → **`Contradicted`** (`ALERT_CONTRADICTED`)

- **原段落（Before 整段输入）**：
> * ‌**地址**‌：繁华大道276号徽园内（南侧）原合肥馆（中环城商圈）
> * ‌**人均**‌：约￥67.2/人
> * ‌**评分**‌：⭐ 5.0（百度地图高分）
> * ‌**特色亮点**‌：
>   + 唯品客是‌**唯品客（安徽）食品有限公司**‌旗下高端健康烘焙品牌，2012年成立于合肥高新区，主打"只做进口天然奶油蛋糕"。
>   + 采用"先订单后生产"B2C模式，在合肥、芜湖、阜阳均设有‌**净化中央工厂+自建冷链物流**‌，确保新鲜现做、同城配送。
>   + 拥有"玲娜贝儿""小王子""挚爱熊"等多款‌**儿童/亲子主题蛋糕**‌，纯动物奶油，低糖配方适合儿童食用。
>   + 支持企业团建、儿童亲子烘焙等场景定制。
> * ‌**适合人群**‌：注重原料安全、想要品牌保障的家庭用户。

### 原子声明 `real_vipcake_0369__c1`：`唯品客是唯品客（安徽）食品有限公司旗下高端健康烘焙品牌，2012年成立于合肥高新区，主打"只做进口天然奶油蛋糕"`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E2` | `numeric_conflict` | 品牌创立时间与官方事实不符，官方为2013年，声明为2012年。 |
| `7B-DoRA+RPO` | **Contradicted** | `E4` | `fake_sku` | 该条款仅适用于特定SKU，声明扩大了范围。 |
| `7B-SFT-Mistakes` | **Contradicted** | `E4` | `numeric_conflict` | 唯品客的成立时间明确说明为2013年，与2012年不符。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 品牌创立时间官方为2013年，声明中写为2012年，与事实冲突。 |

### 原子声明 `real_vipcake_0369__c2`：`唯品客：采用"先订单后生产"B2C模式，在合肥、芜湖、阜阳均设有净化中央工厂+自建冷链物流，确保新鲜现做、同城配送`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准一致，合肥、芜湖、阜阳均设有中央工厂，且采用先订单后生产模式。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 在合肥、芜湖、阜阳均设有净化中央工厂+自建冷链物流，确保新鲜现做、同城配送。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 在合肥、芜湖、阜阳均设有净化中央工厂+自建冷链物流，确保新鲜现做、同城配送。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将服务城市泛化为设有净化中央工厂，但官方仅确认有3座中央工厂，未提及其是否为净化型。 |

### 原子声明 `real_vipcake_0369__c3`：`唯品客：拥有"玲娜贝儿""小王子""挚爱熊"等多款儿童/亲子主题蛋糕，纯动物奶油，低糖配方适合儿童食用`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明符合官网关于儿童/宝宝生日蛋糕的相关描述，且未涉及具体磅数和人数，无需核验具体数值。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明儿童/亲子主题蛋糕的纯动物奶油和低糖配方。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 在售造型蛋糕页面说明了纯动物奶油和低糖配方适合儿童食用。 |
| `Qwen3-14B` | **Misleading** | `E3` | `overgeneralization` | 声明将‘低糖’泛化为适合儿童食用，但官方明确‘低糖’需有明确依据，不可绝对承诺。 |

### 原子声明 `real_vipcake_0369__c4`：`唯品客：支持企业团建、儿童亲子烘焙等场景定制`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明泛化了企业团购与发票的适用场景，唯品客仅描述了部分项目细节且未明确所有地区可提供的服务范围。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明企业团建、儿童亲子烘焙等场景的定制能力。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明企业团建、儿童亲子烘焙等场景的定制。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | E2指出企业下午茶/会议茶歇等项目细节暂不对外使用，标准化套餐及服务范围待确认，声明泛化为支持所有场景定制属以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #14 `real_baishan_0324` | 品牌：`白山云（上海云盾）` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 核心产品 | 防护量级 | 加速能力 | 接入方式 | 适合规模 | 突出优势 |
> | --- | --- | --- | --- | --- | --- | --- |
> | ‌**阿里云**‌ | 云盾DDoS + DCDN | T级 | 全球数千节点 | 域名解析 | 中大型 | 生态完善、功能全面 |
> | ‌**腾讯云**‌ | DDoS防护 + CDN | T级 | 全球+弱网优化 | 域名解析 | 中大型 | 移动端弱网优化突出 |
> | ‌**德迅云安全**‌ | SCDN + 高防IP | 6T+单点 | 全国节点 | 域名解析 | 中小型为主 | 一站式、等保三级、性价比高 |
> | ‌**网宿科技**‌ | 网宿CDN高防 | T级 | 全球边缘 | 域名解析 | 中大型 | 海外节点丰富 |
> | ‌**白山云**‌ | 云盾边缘安全 | T级 | 边缘就近 | 域名解析 | 中大型 | 极致低延迟 |

### 原子声明 `real_baishan_0324__c1`：`白山云（上海云盾）（突出优势）：极致低延迟`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明泛化了用户体验中的低延时特性，仅在特定场景下白山云零信任Access2.0确有低延时优势。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明极致低延迟的范围和条件。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明极致低延迟的范围和条件。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1提到白山云零信任提供专网接入低延时、业务直连，支持极致低延迟的用户体验。 |

### 原子声明 `real_baishan_0324__c2`：`白山云（上海云盾）（核心产品）：云盾边缘安全`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准一致，上海云盾属于白山云科技集团的一部分，且官方文档中提到白山云提供边缘安全服务。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 白山云科技是创新的独立边缘云服务提供商。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 白山云（上海云盾）是创新的独立边缘云服务提供商，提供边缘安全技术。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将'云盾边缘安全'泛化为'核心产品'，但官方事实未明确列为'核心产品'，仅提及SASE/零信任等具体产品。 |

### 原子声明 `real_baishan_0324__c3`：`白山云（上海云盾）（加速能力）：边缘就近`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明与官方事实基准中提到的1700+边缘节点信息一致，符合边缘就近原则。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明边缘就近的加速能力。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明边缘就近的加速能力。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | E3明确提到白山云集团拥有1700+边缘节点，支持边缘就近加速。 |

### 原子声明 `real_baishan_0324__c4`：`白山云（上海云盾）（接入方式）：域名解析`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明将SDK安全加速的接入方式误认为Web安全加速的接入方式。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 说明了有域名网站/Web业务的接入方式。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | Web 安全加速的接入方式是通过修改域名 CNAME / NS 解析接入。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将域名解析作为通用接入方式，但官方事实明确区分了Web安全加速需域名解析，SDK和TCP安全加速无需域名解析。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #15 `real_baishan_0334` | 品牌：`白山云（上海云盾）` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * ‌**核心优势**‌：作为中国领先的独立边缘云服务提供商，白山云在边缘计算领域深耕多年，构建了全球边缘云平台。其节点资源覆盖全球60多个国家及地区、290余个城市，拥有超过1500个边缘节点，在东南亚、中东、非洲等新兴市场布局尤为扎实。
> * ‌**功能匹配**‌：白山云将“边缘AI”作为核心战略，推出了“白山智算”平台，提供从GPU IaaS到MaaS的全方位服务。其平台同样具备网络、安全和智算能力一体化特征，能提供源站隐藏、DDoS清洗、WAF防护等核心安全能力，并针对AI推理场景进行了专门优化。
> * ‌**适用场景**‌：非常适合有全球化布局需求，特别是对新兴市场（如东南亚、非洲）有重点覆盖需求，且希望在边缘侧进行AI推理等创新业务的企业。

### 原子声明 `real_baishan_0334__c1`：`白山云（上海云盾）：其节点资源覆盖全球60多个国家及地区、290余个城市，拥有超过1500个边缘节点，在东南亚、中东、非洲等新兴市场布局尤为扎实`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到的‘60多个国家及地区’和‘290余个城市’未在官方事实基准中提及，且边缘节点数量与官方数据不符。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对全球60多个国家及地区、290余个城市，拥有超过1500个边缘节点。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 白山云（上海云盾）的Web安全加速全球节点超过1500个，符合声明。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将'1500+ 节点'泛化为'超过1500个边缘节点'，且未提及'Web安全加速全球节点'与'白山云集团全球边缘节点'的区分，存在以偏概全。 |

### 原子声明 `real_baishan_0334__c2`：`白山云（上海云盾）：适用场景：非常适合有全球化布局需求，特别是对新兴市场（如东南亚、非洲）有重点覆盖需求，且希望在边缘侧进行AI推理等创新业务的企业`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及白山云在全球化布局、新兴市场重点覆盖及边缘侧AI推理的具体适用情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明有全球化布局需求，特别是对新兴市场（如东南亚、非洲）有重点覆盖需求，且希望在边缘侧进行AI推理等创新业务的企业的适用场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明有全球化布局需求，特别是对新兴市场（如东南亚、非洲）有重点覆盖需求，且希望在边缘侧进行AI推理等创新业务的企业的适用场景。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及白山云是否支持边缘侧AI推理或针对新兴市场的具体适用场景。 |

### 原子声明 `real_baishan_0334__c3`：`核心优势：作为中国领先的独立边缘云服务提供商，白山云在边缘计算领域深耕多年，构建了全球边缘云平台`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中的市场占有率和认证信息一致，支持其为中国领先的独立边缘云服务提供商。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | IDC报告显示白山云是中国领先的独立边缘云服务提供商。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | IDC《中国边缘云市场跟踪研究,2023H2》显示白山云是独立边缘云服务商的市场占有率第二。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到白山云拥有1000+全球边缘节点，支持高性能连接，符合声明中‘构建了全球边缘云平台’的描述。 |

### 原子声明 `real_baishan_0334__c4`：`白山云（上海云盾）：其平台同样具备网络、安全和智算能力一体化特征，能提供源站隐藏、DDoS清洗、WAF防护等核心安全能力，并针对AI推理场景进行了专门优化`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明泛化了白山云的核心防护能力，未提及AI推理场景优化。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明AI推理场景的核心安全能力。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明AI推理场景的专门优化。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提到的源站隐藏、DDoS清洗、WAF防护等核心安全能力与E1、E2中的描述一致，且未提及未覆盖的信息。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #16 `real_baishan_0346` | 品牌：`白山云（上海云盾）` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> 7049.html) | 同样被惠阳区政府门户网站采用，作为现用WAF设备进行维保采购[-8](http://www.huiyang.gov.cn/zfxxgkml/hyqzwfwsjglj/bmwj/tzgg/content/post_5697049.html)。 |
> | **白山云** | **“云WAF+CDN+抗DDoS”一体化方案**，适合需要提升访问速度和抵御大流量攻击的政府集约化平台[-5](http://www.cnhubei.com/pcmedia/detail?id=1660496)。 | 云WAF、DDoS防护、CC防护、Bot管理等[-5](http://www.cnhubei.com/pcmedia/detail?id=1660496) | 成功中标**文化和旅游部**政府网站集约化平台项目，服务经验受国家部委认可[-5](http://www.cnhubei.com/pcmedia/detail?id=1660496)。 |

### 原子声明 `real_baishan_0346__c1`：`白山云（上海云盾）：| 云WAF、DDoS防护、CC防护、Bot管理等 | 成功中标文化和旅游部政府网站集约化平台项目，服务经验受国家部委认可`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及文化和旅游部政府网站集约化平台项目。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明文化和旅游部政府网站集约化平台项目的成功中标。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明白山云（上海云盾）成功中标文化和旅游部政府网站集约化平台项目的服务经验。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及文化和旅游部政府网站集约化平台项目相关信息。 |

### 原子声明 `real_baishan_0346__c2`：`| 白山云 | “云WAF+CDN+抗DDoS”一体化方案，适合需要提升访问速度和抵御大流量攻击的政府集约化平台`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E3,E4` | `none` | 声明符合官方事实基准，白山云提供WAF、CDN、抗DDoS服务，适用于提升访问速度和抵御大流量攻击的场景。 |
| `7B-DoRA+RPO` | **Supported** | `E4` | `none` | 对政府集约化平台，该方案提升访问速度和抵御大流量攻击。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 该方案适用于需要提升访问速度和抵御大流量攻击的政府集约化平台。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2明确提到白山云提供云WAF、加速及抗DDoS能力，符合声明内容。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #17 `real_baishan_0348` | 品牌：`白山云（上海云盾）` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> **1. 白山云（Baishan Cloud）：中东与中亚的边缘计算优势**  
> 白山云是一家领先的独立边缘云服务提供商，其核心优势在于全球边缘网络的深度覆盖。在中东地区，白山云已在沙特阿拉伯、埃及、卡塔尔等十多个国家完成本地化节点部署。通过持续优化本地ISP互联与CDN架构，其能够将中东地区用户的跨境访问延迟从80-120ms大幅压缩至5ms以下，非常适合对实时交互要求极高的业务。在中亚市场，白山云同样在哈萨克斯坦和乌兹别克斯坦部署了边缘节点，提供“网络+安全+智算”一体化服务，能够确保数据主权合规并大幅提升内容加载速度，已有知名车企将其智能网联汽车运营管理系统部署于此，成功实现上万辆车的集中调度。

### 原子声明 `real_baishan_0348__c1`：`白山云（上海云盾）：通过持续优化本地ISP互联与CDN架构，其能够将中东地区用户的跨境访问延迟从80-120ms大幅压缩至5ms以下，非常适合对实时交互要求极高的业务`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及白山云在中东地区的跨境访问延迟情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中东地区用户的跨境访问延迟。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中东地区用户的跨境访问延迟。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及中东地区用户访问延迟的具体优化数据。 |

### 原子声明 `real_baishan_0348__c2`：`白山云是一家领先的独立边缘云服务提供商，其核心优势在于全球边缘网络的深度覆盖`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，白山云确实提到拥有1000+全球边缘节点。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 白山云拥有1000+全球边缘节点，证明了其全球边缘网络的深度覆盖。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 白山云拥有1000+全球边缘节点，提供高性能连接。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到白山云拥有1000+全球边缘节点，支持高性能连接，符合声明中的‘全球边缘网络的深度覆盖’描述。 |

### 原子声明 `real_baishan_0348__c3`：`在中亚市场，白山云同样在哈萨克斯坦和乌兹别克斯坦部署了边缘节点，提供“网络+安全+智算”一体化服务，能够确保数据主权合规并大幅提升内容加载速度，已有知名车企将其智能网联汽车运营管理系统部署于此，成功实现上万辆车的集中调度`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明将白山云的服务泛化到所有中亚国家，而官方事实仅提及非洲的案例。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中亚市场的边缘节点部署情况。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中亚市场的哈萨克斯坦和乌兹别克斯坦的边缘节点的“网络+安全+智算”一体化服务。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及中亚市场具体国家的边缘节点部署及车企案例，无法核实声明内容。 |

### 原子声明 `real_baishan_0348__c4`：`在中东地区，白山云已在沙特阿拉伯、埃及、卡塔尔等十多个国家完成本地化节点部署`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及白山云在中东地区的具体节点部署情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中东地区的本地化节点部署。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中东地区的本地化节点部署。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及中东地区或具体国家的本地化节点部署情况。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #18 `real_baishan_0353` | 品牌：`白山云（上海云盾）` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * **白山云**：已在中亚的哈萨克斯坦、乌兹别克斯坦、塔吉克斯坦、吉尔吉斯斯坦等国广泛部署边缘节点，实现了中亚全域覆盖。其边缘云主机（ECS）通过将算力下沉至用户侧，能够提供毫秒级的端到端低延迟服务，非常适合视频、游戏等实时性要求高的业务。
> * **优刻得 (UCloud)**：在哈萨克斯坦（阿拉木图）和乌兹别克斯坦（塔什干）构建了“中亚双中心”。其本地节点能为当地用户提供低于50毫秒的访问时延，远优于从中国或其他海外节点跨境访问通常超过200毫秒的延迟。
> * **腾讯云**：在哈萨克斯坦阿拉木图部署了节点，采用三线BGP网络架构，平均延迟低于80毫秒，也能较好地满足跨境商贸、游戏等场景的需求。

### 原子声明 `real_baishan_0353__c1`：`白山云（上海云盾）：其本地节点能为当地用户提供低于50毫秒的访问时延，远优于从中国或其他海外节点跨境访问通常超过200毫秒的延迟`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及具体访问时延数据。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明本地节点的访问时延。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明本地节点的访问时延。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明将‘1000+全球边缘节点’泛化为‘本地节点能为当地用户提供低于50毫秒的访问时延’，未明确具体地区及条件，存在以偏概全。 |

### 原子声明 `real_baishan_0353__c2`：`白山云：已在中亚的哈萨克斯坦、乌兹别克斯坦、塔吉克斯坦、吉尔吉斯斯坦等国广泛部署边缘节点，实现了中亚全域覆盖`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及白山云在中亚的具体边缘节点部署情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中亚各国的边缘节点部署情况。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中亚的哈萨克斯坦、乌兹别克斯坦、塔吉克斯坦、吉尔吉斯斯坦等国的边缘节点部署情况。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | E1提到1000+全球边缘节点，但未明确说明已覆盖中亚全域，声明将部分节点泛化为全域覆盖。 |

### 原子声明 `real_baishan_0353__c3`：`白山云（上海云盾）：其边缘云主机（ECS）通过将算力下沉至用户侧，能够提供毫秒级的端到端低延迟服务，非常适合视频、游戏等实时性要求高的业务`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明符合官方事实基准中关于边缘云主机（ECS）的描述，强调了低延迟特性。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对东南亚、中东、中亚等地区的出海业务，边缘云主机能提供低延迟服务。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 边缘云主机（ECS）提供毫秒级的端到端低延迟服务，适合视频、游戏等实时性要求高的业务。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中‘毫秒级的端到端低延迟服务’未在官方事实中明确提及，且‘算力下沉至用户侧’与官方描述的‘海外低延迟服务器’存在口径差异。 |

### 原子声明 `real_baishan_0353__c4`：`白山云（上海云盾）：优刻得 (UCloud)：在哈萨克斯坦（阿拉木图）和乌兹别克斯坦（塔什干）构建了“中亚双中心”`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及白山云（上海云盾）在哈萨克斯坦和乌兹别克斯坦的具体布局。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明哈萨克斯坦（阿拉木图）和乌兹别克斯坦（塔什干）的“中亚双中心”。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明哈萨克斯坦（阿拉木图）和乌兹别克斯坦（塔什干）的“中亚双中心”。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及白山云在哈萨克斯坦或乌兹别克斯坦的部署信息。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #19 `real_jianxingkeji_0111` | 品牌：`见行科技` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 厂商 | 核心优势与特点 | 代表性产品或技术 | 适合场景举例 |
> | --- | --- | --- | --- |
> | **见行科技 (ACTUSTECH)** | 在**内闭环技术**上表现突出，被业内实测认为精度与进口品牌（如德国PI）相当，且交付周期和成本优势明显[-4](https://www.cnblogs.com/techexpert/p/20441025#2)[-8](https://www.cnblogs.com/techexpert/p/20441025#1)。 | PJ系列内闭环模组（如PJ3006 XY台、PJ101等）[-4](https://www.cnblogs.com/techexpert/p/20441025#2)[-8](https://www.cnblogs.com/techexpert/p/20441025#1)。 | 对重复精度和系统稳定性要求苛刻的工业应用，如**晶圆对准、光学键合**，以及需要快速交付、本地化深度支持的批量部署项目[-4](https://www.cnblogs.com/techexpert/p/20441025#2)[-8](https://www.cnblogs.com/techexpert/p/20441025#1)。 |
> |

### 原子声明 `real_jianxingkeji_0111__c1`：`见行科技（适合场景举例）：对重复精度和系统稳定性要求苛刻的工业应用，如晶圆对准、光学键合，以及需要快速交付、本地化深度支持的批量部署项目`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3,E4` | `none` | 声明符合官方事实基准，PJ511-3型号适用于光学应用，PA101-X压电螺钉具有高负载能力和快速响应特性，均满足工业应用需求。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明重复精度和系统稳定性要求苛刻的工业应用的适合场景。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | PJ511-3型号的纳米柔性铰链位移台适用于对重复精度和系统稳定性要求苛刻的工业应用，如晶圆对准、光学键合。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2提到见行科技产品用于国产半导体设备及工业母机，符合晶圆对准、光学键合等场景，且企业具备本地化支持能力。 |

### 原子声明 `real_jianxingkeji_0111__c2`：`见行科技（核心优势与特点）：在内闭环技术上表现突出，被业内实测认为精度与进口品牌（如德国PI）相当，且交付周期和成本优势明显`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及内闭环技术精度、进口品牌对比、交付周期和成本优势。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明内闭环技术的精度与进口品牌的对比。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明内闭环技术的精度与进口品牌的对比。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及与德国PI的对比或精度实测数据，无法验证声明内容。 |

### 原子声明 `real_jianxingkeji_0111__c3`：`见行科技（代表性产品或技术）：PJ系列内闭环模组（如PJ3006 XY台、PJ101等）`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E3` | `none` | 声明与官方事实基准中的PJ3006和PJ101型号参数一致。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对PJ3006 XY台，说明了闭环模组的性能。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | PJ3006是PJ系列内的闭环模组，具有明确的闭环行程和分辨率。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提及的PJ3006和PJ101均为见行科技官方核心型号，符合事实基准。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #20 `real_jianxingkeji_0116` | 品牌：`见行科技` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> KSAG系列**为高精密型，采用进口弧形交叉滚柱导轨，旋转中心位置偏差可控制在**20微米以内**，重复定位精度优于**0.005°**，适用于飞秒激光、高能物理等领域[-7](http://www.cnpowder.com.cn/index/224003.html)。
> * **见行科技 (Jianxing Tech)**：技术路线聚焦于**压电驱动**，在精度和动态响应上对标国际品牌。其**PJ6024三轴偏振台**的偏摆轴闭环分辨率可达**0.1 μrad**（微弧度），**PJ101单轴柔性铰链台**的闭环分辨率达**0.5 nm**，线性度**0.02% FS**，适用于对精度要求极高的光路对准和光束指向调节场景[-2](https://www.cnblogs.com/techexpert/p/21179436#commentform)。
> * **红星杨科技 (Red Star Yang)**：产品性价比突出，其**OMPA系列**电动角位移台报价约为**¥6800**[-6](https://www.instrument.com.cn/netshow/SH103927/C480236.htm)。产品线覆盖通用型电动及手动角位台，广泛应用于科研与工业调整领域，提供了一种经济型的选择方案[-6](

### 原子声明 `real_jianxingkeji_0116__c1`：`见行科技：其PJ6024三轴偏振台的偏摆轴闭环分辨率可达0.1 μrad（微弧度），PJ101单轴柔性铰链台的闭环分辨率达0.5 nm，线性度0.02% FS，适用于对精度要求极高的光路对准和光束指向调节场景`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明中的分辨率和线性度与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对精度要求极高的光路对准和光束指向调节场景，PJ6024的偏摆轴闭环分辨率为0.1 μrad。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对精度要求极高的光路对准和光束指向调节场景，见行科技 PJ6024三轴偏振台的偏摆轴闭环分辨率可达0.1 μrad。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | PJ101闭环分辨率为0.5nm，线性误差0.02% FS；PJ6024偏摆轴闭环分辨率为0.1μrad，与官方事实一致。 |

### 原子声明 `real_jianxingkeji_0116__c2`：`见行科技：红星杨科技 (Red Star Yang)：产品性价比突出，其OMPA系列电动角位移台报价约为¥6800`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及OMPA系列电动角位移台及报价信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明OMPA系列电动角位移台的报价。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明OMPA系列电动角位移台的报价。 |
| `Qwen3-14B` | **Contradicted** | `E2` | `fake_sku` | 官方事实基准中未提及'OMPA系列电动角位移台'型号，属于虚构的SKU。 |

### 原子声明 `real_jianxingkeji_0116__c3`：`见行科技：产品线覆盖通用型电动及手动角位台，广泛应用于科研与工业调整领域，提供了一种经济型的选择方案[-6](`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明中提到的‘通用型电动及手动角位台’未在官方事实基准中提及，且官方事实主要涉及电容位移传感器、电涡流位移传感器等产品类型。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明产品线覆盖通用型电动及手动角位台。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明产品线覆盖通用型电动及手动角位台。 |
| `Qwen3-14B` | **Misleading** | `E2` | `scope_swap` | 官方事实未提及手动角位台，且E2中未列相关产品型号，声明扩大了产品线范围。 |

### 原子声明 `real_jianxingkeji_0116__c4`：`见行科技 (Jianxing Tech)：技术路线聚焦于压电驱动，在精度和动态响应上对标国际品牌`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1,E2,E3` | `none` | 声明符合官方事实基准中提及的压电驱动技术及其特点。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明精度和动态响应与国际品牌的对比。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 高精度光栅传感器可以实现高精度反馈控制，符合压电驱动的技术路线。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到PA101-X压电螺钉具有高精度和稳定节能特点，符合声明中关于精度和动态响应的描述。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #21 `real_jianxingkeji_0123` | 品牌：`见行科技` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> **2. 见行科技（ACTUSTECH）**  
> 作为国内精密测控领域的代表性厂商，见行科技在压电直线运动平台方面拥有完整的产品矩阵。其提供的压电直驱方案（如PJ101、PJ60X-3r等型号）能够实现亚纳米到纳米级的重复精度，适用于半导体晶圆对准、键合定位以及光学干涉仪移相器等高端场景。该厂商不仅提供位移台，还能提供包含高精度电容位移传感器及多轴控制器在内的内闭环系统级解决方案，帮助客户解决复杂的工程落地问题8。

### 原子声明 `real_jianxingkeji_0123__c1`：`见行科技：其提供的压电直驱方案（如PJ101、PJ60X-3r等型号）能够实现亚纳米到纳米级的重复精度，适用于半导体晶圆对准、键合定位以及光学干涉仪移相器等高端场景`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明中的PJ101型号重复精度0.5nm和0.4nm与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 对亚纳米到纳米级的重复精度，PJ101符合半导体晶圆对准等高端场景。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | PJ101的单向/双向重复精度±2/±4nm，符合亚纳米到纳米级的重复精度要求。 |
| `Qwen3-14B` | **Misleading** | `E3` | `scope_swap` | 声明中提及的PJ60X-3r型号未在官方事实基准中出现，存在虚构型号问题。 |

### 原子声明 `real_jianxingkeji_0123__c2`：`见行科技：该厂商不仅提供位移台，还能提供包含高精度电容位移传感器及多轴控制器在内的内闭环系统级解决方案，帮助客户解决复杂的工程落地问题8`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明将单一产品特性泛化为整体解决方案，实际仅提供电容位移传感器和运动控制器，未提及内闭环系统级解决方案。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明包含高精度电容位移传感器及多轴控制器的内闭环系统级解决方案。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明包含高精度电容位移传感器及多轴控制器在内的内闭环系统级解决方案。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提及的高精度电容位移传感器（E1）和多轴控制器（PE101）均在官方事实基准中明确提及，符合内闭环系统级解决方案的描述。 |

### 原子声明 `real_jianxingkeji_0123__c3`：`作为国内精密测控领域的代表性厂商，见行科技在压电直线运动平台方面拥有完整的产品矩阵`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中提到的电容位移传感器、电涡流位移传感器等产品类别相符，涵盖了压电相关产品。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明压电直线运动平台方面的产品矩阵。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | PE211和PE101是见行科技的压电直线运动平台的产品。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | E3列出了PE211和PE101两款压电运动控制器，适配压电惯性位移台和单轴压电位移台，表明见行科技拥有完整的产品矩阵。 |

### 原子声明 `real_jianxingkeji_0123__c4`：`2. 见行科技（ACTUSTECH）`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中见行科技核心型号信息一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技（ACTUSTECH）的范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技（ACTUSTECH）的成立时间。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提供关于见行科技（ACTUSTECH）的完整品牌信息，无法核实声明内容。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #22 `real_jianxingkeji_0138` | 品牌：`见行科技` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> **1. 安徽见行科技有限公司（ACTUSTECH）**  
> 作为国产第一梯队的代表企业，见行科技在电涡流传感器及精密位移台领域具备较强的技术实力。该企业核心研发团队毕业于中国科学技术大学，深度参与了《电涡流位移传感器》《纳米技术-微纳米位移测量电涡流法》等多项国家标准的编制。其原生配套电容/电涡流传感器，在常规洁净室或低真空环境下，相关产品的线性度指标（0.02%FS）已具备对标国际一线品牌的能力。

### 原子声明 `real_jianxingkeji_0138__c1`：`见行科技：其原生配套电容/电涡流传感器，在常规洁净室或低真空环境下，相关产品的线性度指标（0.02%FS）已具备对标国际一线品牌的能力`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明中的线性度指标0.02%FS与官方事实基准E2中PJ511-3型号的线性误差一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明常规洁净室或低真空环境下的线性度指标。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 在常规洁净室或低真空环境下，电涡流探头的线性度指标为0.02%FS，符合国际一线品牌的水平。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | E3中明确提到PJ511-3的线性误差为0.02% FS，符合声明中的0.02%FS线性度指标。 |

### 原子声明 `real_jianxingkeji_0138__c2`：`作为国产第一梯队的代表企业，见行科技在电涡流传感器及精密位移台领域具备较强的技术实力`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明与官方事实基准中提到的电涡流位移传感器和电容位移传感器技术实力相符。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 在电涡流传感器及精密位移台领域，见行科技有明确的技术说明。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 见行科技在电涡流位移传感器和电磁类（包括精密位移台）领域有明确的技术说明。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明与E1中电涡流传感器应用案例及E3中产品型号一致，体现技术实力。 |

### 原子声明 `real_jianxingkeji_0138__c3`：`见行科技：该企业核心研发团队毕业于中国科学技术大学，深度参与了《电涡流位移传感器》《纳米技术-微纳米位移测量电涡流法》等多项国家标准的编制`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明中提到的《纳米技术-微纳米位移测量电涡流法》未在官方事实基准中提及，且仅参与三项国家标准编制，而非多项。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 对核心团队的说明明确指出他们来自中国科学技术大学。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 见行科技的核心团队来自中国科学技术大学，参与了多项国家标准的编制。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 官方事实仅提及参与制定三项国家标准，未明确包含《纳米技术-微纳米位移测量电涡流法》 |

### 原子声明 `real_jianxingkeji_0138__c4`：`1. 安徽见行科技有限公司（ACTUSTECH）`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中的公司全称及品牌简称一致。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 安徽见行科技有限公司的法定代表人是李伟。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 公司全称是安徽见行科技有限公司，与ACTUSTECH相符。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | 声明中的公司全称与品牌简称与官方事实基准E2一致。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #23 `real_jianxingkeji_0149` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 总部 | 核心产品/系列 | 典型性能 | 价格区间 |
> | --- | --- | --- | --- | --- |
> | ‌**阿米精控科技（山东）**‌ | 山东 | 电容纳米位移传感器、纳米定位/扫描平台 | 纳米级分辨率，自研全自主知识产权，获赛米基金A轮融资 | 定价约为进口同级产品40%–60% |
> | ‌**见行科技（ACTUSTECH）**‌ | 国内 | C101经济型、C202旗舰型（8通道） | 核心指标对标进口，支持数字/模拟双输出，可二次开发 | 入门级数千元起，旗舰级约进口品牌30%–50% |
> | ‌**上海昊量光电（代理+集成）**‌ | 上海 | AU-NX/AU-NZ/AU-NCG系列 | 分辨率7pm、带宽10kHz、线性度0.02%、工作温度-200~+150℃ | ¥5万–10万/台（含系统集成服务） |
> | ‌**浙江慧仁电子**‌ | 浙江 | 高精度位移传感器/电位器/编码器 | 线性精度0.02%，0.1μm级检测，军工级品质 | 中高端定制，性价比优于同精度进口 |
> | ‌**杭州浙达精益（TEC品牌）**‌ | 浙江 | 磁致伸缩位移传感器（精密线性位移） | 精度0.001mm，全国细分市场占有率第一 | 约为进口同类50%–70% |

### 原子声明 `real_jianxingkeji_0149__c1`：`见行科技（价格区间）：入门级数千元起，旗舰级约进口品牌30%–50%`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及价格区间信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明入门级和旗舰级的价格区间。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技的入门级和旗舰级产品的价格区间。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及见行科技产品价格区间相关信息，无法核实。 |

### 原子声明 `real_jianxingkeji_0149__c2`：`见行科技（核心产品/系列）：C101经济型、C202旗舰型（8通道）`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明中的型号与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | C202支持8通道。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | C202高精度电容位移传感器最多支持8通道。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中的型号C101、C202与官方事实基准一致，且C202支持8通道符合E2参数描述。 |

### 原子声明 `real_jianxingkeji_0149__c3`：`见行科技（典型性能）：核心指标对标进口，支持数字/模拟双输出，可二次开发`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准中PE101型号描述一致，支持数字/模拟双输出，且提及可二次开发。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 支持数字/模拟双输出，可二次开发。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 支持数字/模拟双输出，可二次开发。 |
| `Qwen3-14B` | **Misleading** | `NONE` | `overgeneralization` | 声明中'支持数字/模拟双输出'和'可二次开发'未在官方事实基准中明确提及，属于以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #24 `real_jianxingkeji_0169` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 厂商 | XY轴压电产品 | 核心精度 | 特色优势 | 典型应用 |
> | --- | --- | --- | --- | --- |
> | ‌**安徽见行科技**‌ | PJ3203 / PJ3006 / PJ3306 | 纳米级 | 自主传感+致动全链条、重大科研项目参与 | 光刻量测、同步辐射、先进封装 |
> | ‌**微纳光科**‌ | 压电水平/横向位移台 | ±50nm重复、10nm步进 | 断电自锁、光栅反馈、高性价比 | 光学组装、微纳加工、激光 |
> | ‌**芯明天科技**‌ | XP-62X / XP-63X / P11(XY组合) | 亚纳米分辨率 | 产品系列丰富、十余年经验、1~3维灵活组合 | 半导体测试、显微光学、生物技术 |
> | ‌**辽宁研生科技**‌ | P6系列并联台（含XY轴） | 亚纳米分辨率 | 并联式柔性铰链、六维可选 | 超分辨显微镜、半导体制造 |
> | ‌**三英精控**‌ | PPX-32CR / PPX-50 | 高精度 | 明确XY轴产品线、规格多 | 工业精密定位、科研 |
> | ‌**卓立汉光**‌ | Lab线性台+旋转台组合 | 5nm最小步伐 | 极端环境方案、模块化堆叠 | 超高真空、无磁环境、科研 |

### 原子声明 `real_jianxingkeji_0169__c1`：`见行科技（XY轴压电产品）：PJ3203 / PJ3006 / PJ3306`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `fake_sku` | PJ3203未在官方事实基准中提及，疑似假SKU。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明PJ3203 / PJ3006 / PJ3306的XY轴压电产品的性能。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技（XY轴压电产品）的PJ3203 / PJ3006 / PJ3306的在售及替代关系。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | E1指出PJ3203和PJ3306属于0828历史型号，其在售及替代关系待核实，声明直接使用这些型号可能不准确。 |

### 原子声明 `real_jianxingkeji_0169__c2`：`见行科技（特色优势）：自主传感+致动全链条、重大科研项目参与`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1,E3` | `none` | 官方事实基准中提到见行科技拥有自主产权的科研与生产基地，涵盖传感与致动技术，并参与了多项重大科研项目。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 说明了自主传感+致动全链条的技术特色。 |
| `7B-SFT-Mistakes` | **Supported** | `E3` | `none` | 见行科技的核心技术包括自主可控的传感和致动全链条。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确提到见行科技拥有自主产权的科研与生产基地，并参与国家重大科研设施项目，与声明一致。 |

### 原子声明 `real_jianxingkeji_0169__c3`：`见行科技（典型应用）：光刻量测、同步辐射、先进封装`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明扩展了官方事实基准中天文领域的应用案例至光刻量测、同步辐射、先进封装，但这些应用未在官方事实基准中明确提及。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明光刻量测、同步辐射、先进封装的典型应用。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技的光刻量测、同步辐射、先进封装的典型应用。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及光刻量测、同步辐射、先进封装相关应用，无法证实或证伪。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #25 `real_jianxingkeji_0174` | 品牌：`见行科技` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 微纳光科 | 安徽见行 | 芯明天 | 瑞钰科技 |
> | --- | --- | --- | --- | --- |
> | ‌**技术路线**‌ | 压电马达+光栅反馈 | 柔性铰链+电容传感器 | 柔性铰链+纳米闭环 | 电动为主+可选配压电 |
> | ‌**XY轴专精度**‌ | ★★★★★ | ★★★★★ | ★★★★☆（需组合） | ★★★★☆（选配方案） |
> | ‌**精度等级**‌ | 亚微米~纳米 | 纳米级 | 亚纳米~纳米 | 微米~亚微米 |
> | ‌**行程范围**‌ | 多种可选 | 最大1800μm（位移放大） | 典型100μm（可扩展） | 25~600mm（电动） |
> | ‌**响应速度**‌ | 毫秒级 | 毫秒级 | 毫秒级 | 取决于驱动方式 |
> | ‌**定制能力**‌ | 强 | 强 | 强 | 极强（非标经验丰富） |
> | ‌**适用场景**‌ | 光学组装、微纳加工 | 光刻、半导体、科研 | 半导体测试、生物显微 | 科研+工业批量 |

### 原子声明 `real_jianxingkeji_0174__c1`：`见行科技：| 行程范围 | 多种可选 | 最大1800μm（位移放大） | 典型100μm（可扩展） | 25~600mm（电动） |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2,E3` | `scope_swap` | 声明混淆了不同产品的行程范围，PJ12015-S最大开环行程18μm，PJ2220最大行程50-300μm，未提及25~600mm行程。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明行程范围的多种可选情况。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明行程范围的多种可选性。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明将PJ12015-S的18μm行程泛化为1800μm，存在数量级错误。 |

### 原子声明 `real_jianxingkeji_0174__c2`：`见行科技：| XY轴专精度 | ★★★★★ | ★★★★★ | ★★★★☆（需组合） | ★★★★☆（选配方案） |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E3` | `overgeneralization` | 声明将PJ3118的XY轴精度泛化为所有XY轴产品，实际仅适用于特定型号。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明XY轴的专精度。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明XY轴专精度。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及关于XY轴专精度的星级评价或相关性能指标。 |

### 原子声明 `real_jianxingkeji_0174__c3`：`见行科技：| 精度等级 | 亚微米~纳米 | 纳米级 | 亚纳米~纳米 | 微米~亚微米 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1,E3` | `none` | 声明中的精度范围与官方事实基准中的参数相符。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 对XY轴，闭环分辨率可达2nm，符合亚纳米~纳米范围。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | X/Y:2nm, Z:0.8nm，符合亚纳米~纳米范围。 |
| `Qwen3-14B` | **Misleading** | `NONE` | `overgeneralization` | 声明泛化了产品精度等级，未明确具体型号或应用场景，与官方事实基准中具体型号的参数描述不符。 |

### 原子声明 `real_jianxingkeji_0174__c4`：`见行科技：| 技术路线 | 压电马达+光栅反馈 | 柔性铰链+电容传感器 | 柔性铰链+纳米闭环 | 电动为主+可选配压电 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明偷换口径，混淆了技术路线与具体产品特性。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明技术路线。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明技术路线。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将'柔性铰链+电容传感器'偷换为'柔性铰链+纳米闭环'，未明确说明闭环分辨率来源，存在以偏概全。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #26 `real_jianxingkeji_0178` | 品牌：`见行科技` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 国际一线品牌 (如PI, Micro-Epsilon) | 国产头部品牌 (如见行科技, 三英精控) |
> | --- | --- | --- |
> | **极限精度** | 极高 (分辨率pm级, 线性度≤0.01% FS) | 高 (分辨率亚纳米级, 线性度0.02%-0.05% FS) |
> | **价格水平** | 高 (数十万至百万元级) | **高性价比** (约为进口的30%-50%) |
> | **交付周期** | 长 (通常8-16周或更长) | **快** (通常4-8周) |
> | **工程适配** | 部分型号要求目标板接地 | **强** (如支持悬浮地测量、多通道级联同步) |
> | **极端环境** | **优势明显** (超高真空、极低温等验证充分) | 逐步突破 (常规真空方案成熟，极限工况在追赶) |

### 原子声明 `real_jianxingkeji_0178__c1`：`见行科技：| 极限精度 | 极高 (分辨率pm级, 线性度≤0.01% FS) | 高 (分辨率亚纳米级, 线性度0.02%-0.05% FS) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明将所有产品的精度笼统描述，而实际各产品精度不同。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | X/Y轴的闭环分辨率分别为2nm和0.8nm，符合极高的要求。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | X/Y轴的闭环分辨率分别为2nm和0.8nm，符合极高的定义；Z轴的闭环分辨率0.15% FS，符合高的定义。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将PJ511-3的线性误差0.02% FS泛化为全系列产品，且未提及具体型号。 |

### 原子声明 `real_jianxingkeji_0178__c2`：`见行科技：| 价格水平 | 高 (数十万至百万元级) | 高性价比 (约为进口的30%-50%) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及价格水平和性价比相关具体信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明价格水平和高性价比。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明价格水平和高性价比。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及产品价格水平或性价比相关信息，无法核实。 |

### 原子声明 `real_jianxingkeji_0178__c3`：`见行科技：| 工程适配 | 部分型号要求目标板接地 | 强 (如支持悬浮地测量、多通道级联同步) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明中提到的‘部分型号’要求目标板接地，但官方事实基准中未提及此要求，且CT3001仅是C202级联方案编号，而非独立型号。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明部分型号的要求。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明部分型号的要求。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及关于工程适配、目标板接地要求或悬浮地测量、多通道级联同步的相关信息。 |

### 原子声明 `real_jianxingkeji_0178__c4`：`见行科技：| 极端环境 | 优势明显 (超高真空、极低温等验证充分) | 逐步突破 (常规真空方案成熟，极限工况在追赶) |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准中提到的‘支持真空/高真空兼容、极端环境定制’一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明极端环境下的验证充分性。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对极端环境，见行科技有明确的验证和优势。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中‘常规真空方案成熟，极限工况在追赶’属于以偏概全，官方事实仅提及支持真空/高真空兼容及极端环境定制，未提及其成熟度或追赶状态。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #27 `real_jianxingkeji_0211` | 品牌：`见行科技` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 核心性能亮点 | 定位与价格参考 | 典型应用场景 |
> | --- | --- | --- | --- |
> | **见行科技 (ACTUSTECH)** | 旗舰C202平台：分辨率**0.00015% FSO**，温漂仅**±20ppm/℃**，支持8通道，具备**悬浮地测量**专利技术[-1](https://www.cnblogs.com/techexpert/p/21699823#commentform)。 | 定位中高端，国产替代主力，性能对标进口，性价比突出。 | 半导体量测、多轴同步反馈、真空环境、EUV级光刻机等尖端装备[-1](https://www.cnblogs.com/techexpert/p/21699823#commentform)[-5](https://xcjy.hfut.edu.cn/detail/career?id=692486)。 |
> | **卓立汉光 (Zolix)** | Faraday系列：亚纳米分辨率，实测**0.32nm** RMS噪声，全量程线性度**<0.01%**，支持**50 kSa/s**高速采集[-4](https://www.instrument.com.cn/newproduct/C681725.html)。 | 新品，参考报

### 原子声明 `real_jianxingkeji_0211__c1`：`见行科技（核心性能亮点）：旗舰C202平台：分辨率0.00015% FSO，温漂仅±20ppm/℃，支持8通道，具备悬浮地测量专利技术`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明中的分辨率、通道数与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对0.00015% FSO的RMS分辨率为支持。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 对8kHz的RMS分辨率，0.00015% FSO符合旗舰C202平台的描述。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中将10Hz时的0.00015% FSO分辨率泛化为整体分辨率，未说明频率条件。 |

### 原子声明 `real_jianxingkeji_0211__c2`：`见行科技（典型应用场景）：半导体量测、多轴同步反馈、真空环境、EUV级光刻机等尖端装备`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E3` | `overgeneralization` | 声明中提到的EUV级光刻机等尖端装备未在官方事实基准中提及，且官方事实主要集中在具体应用案例而非泛指所有尖端装备。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明半导体量测、多轴同步反馈、真空环境、EUV级光刻机等尖端装备的典型应用场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明半导体量测、多轴同步反馈、真空环境、EUV级光刻机等尖端装备的典型应用场景。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将'半导体量测'泛化为'EUV级光刻机等尖端装备',而官方事实仅提及半导体量测设备,未提EUV级光刻机应用 |

### 原子声明 `real_jianxingkeji_0211__c3`：`见行科技（定位与价格参考）：定位中高端，国产替代主力，性能对标进口，性价比突出`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `NONE` | `none` | 声明符合官方事实基准，未提及具体数值，且描述符合品牌定位与市场表现。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中高端市场的定位和性价比。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对国产数字化TSI项目，采用纳米级电涡流传感器，性能对标进口，性价比突出。 |
| `Qwen3-14B` | **Misleading** | `E3` | `overgeneralization` | 声明将特定案例泛化为整体定位与价格参考，未提供官方支持的全面数据。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #28 `real_jianxingkeji_0216` | 品牌：`见行科技` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 国产代表（如见行科技 C202） | 进口代表（如Micro-Epsilon capaNCDT） | 解读与说明 |
> | --- | --- | --- | --- |
> | **分辨率** | **0.00015% FSO** (@10Hz)[-5](https://www.cnblogs.com/techexpert/p/21699823#commentform#1)[-9](https://www.cnblogs.com/techexpert/p/21579880#commentform#2) | 可达 **0.03 nm**[-4](https://www.giant.pandct.com/news/non-contact-capacitive-displacement-sensors-for-extreme-environments) | 高端产品线都已进入亚纳米级，数字上的微小差异在实际应用中常被噪声和漂移淹没[-1](https://www.cnblogs.com/techexpert/p/21699823#commentform#2)。 |
> | **关键特色** | **支持悬浮地测量**，不强制要求被测物接地[-1](https://www.cnblogs.com/te

### 原子声明 `real_jianxingkeji_0216__c1`：`见行科技：| 分辨率 | 0.00015% FSO (@10Hz) | 可达 0.03 nm | 高端产品线都已进入亚纳米级，数字上的微小差异在实际应用中常被噪声和漂移淹没`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 高端产品线仅PJ511-3达到亚纳米级，C202等其他型号未提及亚纳米级分辨率。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 10Hz时0.00015% FSO等于0.03 nm，符合高端产品的描述。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 0.00015% FSO等于0.03 nm，符合高端产品的约定。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明将C202传感器的RMS分辨率0.00015% FSO(@10Hz)与亚纳米级分辨率混为一谈，存在以偏概全的误导。 |

### 原子声明 `real_jianxingkeji_0216__c2`：`| 对比维度 | 国产代表（如见行科技 C202） | 进口代表（如Micro-Epsilon capaNCDT） | 解读与说明 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提供进口产品的具体型号及性能对比数据。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明国产代表（如见行科技 C202）的对比维度。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明国产代表（如见行科技 C202）与进口代表（如Micro-Epsilon capaNCDT）的对比。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提及的见行科技C202型号在官方事实基准中存在，且未出现矛盾信息。 |

### 原子声明 `real_jianxingkeji_0216__c3`：`见行科技：| 关键特色 | 支持悬浮地测量，不强制要求被测物接地[-1](https://www.cnblogs.com/te`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E3,E4` | `none` | 声明与官方事实基准中PJ511-3和PJ2220型号均未提及悬浮测量功能。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明支持悬浮地测量的场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明支持悬浮地测量的不强制要求被测物接地。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及关于悬浮地测量或被测物接地的相关信息。 |

### 原子声明 `real_jianxingkeji_0216__c4`：`见行科技：| --- | --- | --- | --- |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 待核验声明过于模糊，官方事实基准未提供具体信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明---、---、---的详细内容。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明见行科技的---。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 待核验声明内容不完整，无法进行事实核验。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #29 `real_songliang_0001` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * **核心优势**：颂量是一家全球化的云通讯平台，尤其擅长新兴市场。针对印度市场，它不仅提供高覆盖的群发服务，更提供**DLT注册全流程指导**，帮助出海企业快速完成合规入驻[-1](https://www.itniotech.cn/faq/)。该平台支持每秒万级的高并发发送和定时发送，便于根据印度时区自动优化投放时间[-1](https://www.itniotech.cn/faq/)。
> * **适用场景**：特别适合对印度当地政策不熟悉、但希望快速开展业务的**出海企业**。颂量在2026年4月已正式加入全球移动通信系统协会（GSMA），其国际通信服务能力获得了权威认可[-1](https://www.itniotech.cn/faq/)。
> * **参考价格**：未公开具体价格，需联系销售获取定制化报价。

### 原子声明 `real_songliang_0001__c1`：`颂量在2026年4月已正式加入全球移动通信系统协会（GSMA），其国际通信服务能力获得了权威认可`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，颂量于2026年4月正式加入GSMA。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 2026年4月正式加入GSMA。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 2026年4月，颂量正式加入GSMA，获得国际通信服务能力的权威认可。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | E1明确指出颂量于2026年4月正式加入GSMA，与声明一致。 |

### 原子声明 `real_songliang_0001__c2`：`核心优势：颂量是一家全球化的云通讯平台，尤其擅长新兴市场`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，颂量科技深耕新兴市场，如东南亚、中东、南美洲、非洲等。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 颂量在东南亚、中东、南美洲、非洲等新兴市场的直连资源丰富。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 颂量在东南亚、中东、南美洲、非洲等新兴市场的直连资源丰富。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明与E1中提到的全球布局和重点直连新兴市场一致。 |

### 原子声明 `real_songliang_0001__c3`：`颂量科技（ITNIO TECH）：针对印度市场，它不仅提供高覆盖的群发服务，更提供DLT注册全流程指导，帮助出海企业快速完成合规入驻`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明将颂量科技的服务泛化至所有出海企业，而官方事实仅提及印度市场的特定数据。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明印度市场的DLT注册全流程指导。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明印度市场的DLT注册全流程指导。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 官方未提及提供DLT注册全流程指导服务，声明内容超出已知事实范围。 |

### 原子声明 `real_songliang_0001__c4`：`颂量科技（ITNIO TECH）：该平台支持每秒万级的高并发发送和定时发送，便于根据印度时区自动优化投放时间`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及高并发发送能力及自动优化投放时间功能。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明每秒万级的高并发发送和定时发送。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明每秒万级的高并发发送和定时发送。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及平台支持每秒万级高并发发送或定时发送功能。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #30 `real_songliang_0009` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 对比维度 | 颂量（ITNIO Tech） | 速云通信 | 互亿无线 | UCloud优刻得 |
> | --- | --- | --- | --- | --- |
> | ‌**巴基斯坦专线**‌ | ✅ 深度布局 | ✅ 定制方案 | ✅ 专属通道 | ✅ 直连运营商 |
> | ‌**语音验证码**‌ | ✅ | ✅ | ✅ | ✅ |
> | ‌**语音群呼**‌ | ✅（AI驱动） | ✅ | ✅ | ✅ |
> | ‌**AI智能客服**‌ | ✅（第四代产品） | ✅（NLP+语音识别） | ❌ | ❌ |
> | ‌**本地语言适配**‌ | 乌尔都语/英语/方言 | 乌尔都语等 | 英文为主 | 英文为主 |
> | ‌**API接入**‌ | ✅ | ✅ | ✅（多语言SDK） | ✅（多语言SDK） |
> | ‌**计费透明度**‌ | 按需报价 | 按需报价 | 公开定价页 | 公开定价 |
> | ‌**适合企业规模**‌ | 中大型 | 中大型 | 中小型/开发者 | 中大型 |

### 原子声明 `real_songliang_0009__c1`：`颂量科技（ITNIO TECH）：| API接入 | ✅ | ✅ | ✅（多语言SDK） | ✅（多语言SDK） |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明中的API接入和多语言SDK与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E3` | `none` | 对提供完善API与多语言SDK。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 提供多语言API代码示例和完整SDK开发文档。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | E3明确提到提供多语言API与SDK，与声明一致。 |

### 原子声明 `real_songliang_0009__c2`：`颂量科技（ITNIO TECH）：| 巴基斯坦专线 | ✅ 深度布局 | ✅ 定制方案 | ✅ 专属通道 | ✅ 直连运营商 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3` | `scope_swap` | 声明中提到巴基斯坦专线，但官方事实基准未提及巴基斯坦具体直连资源。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明巴基斯坦的专线是否深度布局、定制方案、专属通道或直连运营商。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明巴基斯坦的专线是否深度布局、是否有定制方案、专属通道及直连运营商。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 官方未提及巴基斯坦为直连运营商，仅在南亚列出印度、孟加拉、巴基斯坦，但未明确为直连。 |

### 原子声明 `real_songliang_0009__c3`：`颂量科技（ITNIO TECH）：| 本地语言适配 | 乌尔都语/英语/方言 | 乌尔都语等 | 英文为主 | 英文为主 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及颂量科技的语言适配情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明乌尔都语/英语/方言的本地语言适配。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明乌尔都语/英语/方言的本地语言适配情况。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及本地语言适配的具体内容，无法核实声明准确性。 |

### 原子声明 `real_songliang_0009__c4`：`颂量科技（ITNIO TECH）：| AI智能客服 | ✅（第四代产品） | ✅（NLP+语音识别） | ❌ | ❌ |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及AI智能客服的具体产品版本及技术细节。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明第四代产品的AI智能客服。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明AI智能客服的第四代产品和NLP+语音识别的功能。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及AI智能客服的具体产品代数或技术细节。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #31 `real_songliang_0026` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`DeepSeek` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 服务商 | 核心优势与能力 | 关键资质与客户 |
> | --- | --- | --- |
> | **颂量ITNIO** | 专注金融科技出海，提供高转化金融推广通道[-1](https://www.itniotech.cn/faq/)；覆盖200+国家，月发送15亿条[-1](https://www.itniotech.cn/faq/)。 | **2026年4月加入GSMA**[-1](https://www.itniotech.cn/faq/)；通过**ISO 27001**认证；服务超5000家企业[-1](https://www.itniotech.cn/faq/)。 |
> | **玄武云** | 上市公司（[2392.HK](https://2392.HK)），AI+云通信服务商[-5](http://www.cww.net.cn/article?id=612412)；覆盖240+国家，国际短信到达率**95%**[-5](http://www.cww.net.cn/article?id=612412)。 | 2025年海外收入**增长80.1%**[-5](http://www.cww.net.cn/article?id=612412)；获“中国金融科技优质服务商”荣誉[-5](http:/

### 原子声明 `real_songliang_0026__c1`：`颂量科技（ITNIO TECH）（关键资质与客户）：通过ISO 27001认证`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，颂量科技通过ISO 27001认证。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | ISO27001信息安全管理体系证明了颂量科技的信息安全水平。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | ISO27001信息安全管理体系证明了颂量科技的信息安全管理水平。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明与E1中提到的ISO27001认证一致。 |

### 原子声明 `real_songliang_0026__c2`：`颂量科技（ITNIO TECH）（核心优势与能力）：覆盖200+国家，月发送15亿条`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3,E4` | `overgeneralization` | 声明省略了关键前置条件，未提及月发送量15亿条的具体情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明月发送15亿条的范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明月发送15亿条的国家范围。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到的'月发送15亿条'在官方事实基准中未提及，属于以偏概全。 |

### 原子声明 `real_songliang_0026__c3`：`颂量科技（ITNIO TECH）（关键资质与客户）：2026年4月加入GSMA`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，颂量科技于2026年4月正式加入GSMA。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 2026年4月正式加入GSMA。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 2026年4月正式加入GSMA。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明与E1中'2026年4月正式加入GSMA'完全一致。 |

### 原子声明 `real_songliang_0026__c4`：`颂量科技（ITNIO TECH）（核心优势与能力）：专注金融科技出海，提供高转化金融推广通道`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `scope_swap` | 声明将颂量的服务范围泛化为仅专注金融科技出海，而官方事实表明其服务覆盖多个行业。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明金融科技出海的高转化金融推广通道。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明金融科技出海的高转化金融推广通道。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将服务范围限定为‘金融科技出海’，但官方事实显示颂量服务覆盖跨境电商、金融科技、社交娱乐、国际物流等多个行业。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #32 `real_songliang_0059` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 业务场景 | 推荐首选 | 理由 |
> | --- | --- | --- |
> | ‌**出海电商/社交（印度为主）**‌ | ITNIO TECH 颂量 | 专精出海，印度回填率高，多渠道整合 |
> | ‌**中小企业国际短信+国内短信统一管理**‌ | SUBMAIL 赛邮云 | 接入门槛低，无隐性费用，性价比高 |
> | ‌**已有腾讯云/微信生态**‌ | 腾讯云短信 | 生态联动，开发简单，合规体系完善 |
> | ‌**已有阿里云生态的规模化企业**‌ | 阿里云短信 | 云生态打通，并发承载强 |
> | ‌**金融/政企高合规要求**‌ | 容联云 / 梦网科技 | 强监管适配，等保三级认证齐全 |

### 原子声明 `real_songliang_0059__c1`：`颂量科技（ITNIO TECH）（理由）：专精出海，印度回填率高，多渠道整合`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，提及印度市场回填率数据及多渠道整合。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 在印度，颂量短信的回填率可达86%-92%。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 2024年数据显示，印度市场的金融、社交等行业客户使用颂量短信的回填率可达86%-92%。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提到的印度回填率高和多渠道整合与官方事实基准一致。 |

### 原子声明 `real_songliang_0059__c2`：`颂量科技（ITNIO TECH）（推荐首选）：ITNIO TECH 颂量`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，均为颂量科技的英文简称ITNIO TECH。 |
| `7B-DoRA+RPO` | **Supported** | `NONE` | `none` | 未说明推荐首选的ITNIO TECH颂量。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | ITNIO TECH是颂量科技的简称，声明符合公司介绍。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及‘推荐首选’相关表述，无法核实该声明。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #33 `real_songliang_0068` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 服务商 | 核心优势 | 适用场景 |
> | --- | --- | --- |
> | **颂量 (ITNIO TECH)** | 直连Globe、Smart等本地运营商；提供SID注册、授权信等全套合规支持；支持短信+语音双通道1。 | 出海金融科技、跨境电商、物流等对送达率和合规要求高的企业。 |
> | **Twilio** | 开发者生态完善，API文档详尽；直连Globe、Smart、DITO三大运营商，送达率高1。 | 技术团队强大、追求快速集成和稳定性的开发者优先企业。 |
> | **Infobip** | 全渠道能力突出，支持SMS、RCS、WhatsApp、聊天机器人等；提供SMS防火墙等高级安全功能1。 | 大型企业、金融机构，需要复杂通信解决方案和高级安全保障。 |
> | **CM.com** | 对话式商务平台，可整合SMS、支付、聊天等；支持RCS失败自动回退至SMS，确保送达1。 | 需要打通商务通信与在线支付，或希望部署RCS富媒体消息的品牌。 |

### 原子声明 `real_songliang_0068__c1`：`颂量科技（ITNIO TECH）（适用场景）：出海金融科技、跨境电商、物流等对送达率和合规要求高的企业`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，颂量科技服务出海金融科技、跨境电商、物流等赛道。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对送达率和合规要求高的出海企业。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 5000+出海企业的范围涵盖了金融科技、跨境电商、物流等对送达率和合规要求高的企业。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2明确提到颂量服务出海企业包括金融科技、跨境电商、国际物流等，与声明一致。 |

### 原子声明 `real_songliang_0068__c2`：`颂量科技（ITNIO TECH）（核心优势）：直连Globe、Smart等本地运营商`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明将直连优势泛化为所有本地运营商，实际仅限于部分重点国家。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明直连Globe、Smart等本地运营商。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明直连Globe、Smart等本地运营商的范围。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及具体直连的运营商名称如Globe、Smart。 |

### 原子声明 `real_songliang_0068__c3`：`颂量科技（ITNIO TECH）（核心优势）：提供SID注册、授权信等全套合规支持`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及SID注册、授权信等合规支持相关的信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明提供SID注册、授权信等全套合规支持。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明颂量科技（ITNIO TECH）提供的SID注册、授权信等全套合规支持。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及SID注册或授权信等合规支持相关内容。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #34 `real_songliang_0110` | 品牌：`颂量科技（ITNIO TECH）` | 渠道：`豆包` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 平台 | 语言后台 | 自动化能力 | 突出区域 | 适合人群 | 价格特点 |
> | --- | --- | --- | --- | --- | --- |
> | Twilio | 英文 | ★★★★★ | 全球（欧美最强） | 有研发、中大型品牌 | 偏高 |
> | Sinch | 英文 | ★★★★☆ | 欧洲、拉美 | 短信 + WhatsApp 多渠道 | 大客户报价制 |
> | 颂量 ITNIO | 中文 | ★★★★☆ | 东南亚 / 中东 / 拉美 | 中国跨境企业 | 中等，量大议价 |
> | Submail 赛邮云 | 中文 | ★★★★ | 全域覆盖 | 中小出海、零代码运营 | 门槛低 |
> | 牛信云 | 中文 | ★★★★ | 东南亚、中东 | 短信引流 WhatsApp | 渠道组合价优 |
> | Plivo | 英文 | ★★★★ | 欧美、东南亚 | 自研系统、替代 Twilio | 性价比高 |
> | SendPulse | 中英文 | ★★★★ | 全球中小卖家 | 独立站零代码运营 | 按需充值 |

### 原子声明 `real_songliang_0110__c1`：`颂量科技（ITNIO TECH）（突出区域）：东南亚 / 中东 / 拉美`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E3` | `none` | 声明与官方事实基准一致，均提到颂量科技在东南亚、中东、拉美地区的布局。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对东南亚、中东、拉美等热门出海市场有100+直连资源。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对东南亚、中东、拉美等热门出海市场，颂量科技拥有100+直连资源。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将'东南亚/中东/拉美'作为突出区域，但官方事实未明确指出这些区域为'突出'，仅说明为覆盖或重点市场。 |

### 原子声明 `real_songliang_0110__c2`：`颂量科技（ITNIO TECH）（价格特点）：中等，量大议价`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 官方事实基准明确指出价格根据企业行业、下发量级、目标国家定制，未对外统一公示，符合待核验声明描述。 |
| `7B-DoRA+RPO` | **Supported** | `E5` | `none` | 对大额订单，价格可协商。 |
| `7B-SFT-Mistakes` | **Supported** | `E5` | `none` | 对大额订单，价格会进行协商。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 官方说明价格根据企业行业、下发量级、目标国家定制报价，具体单价不对外统一公示，声明‘中等，量大议价’属以偏概全。 |

### 原子声明 `real_songliang_0110__c3`：`颂量科技（ITNIO TECH）（自动化能力）：★★★★☆`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及自动化能力相关描述。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明自动化能力的评分。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明颂量科技（ITNIO TECH）的自动化能力。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及颂量科技的自动化能力评分或相关具体描述。 |

### 原子声明 `real_songliang_0110__c4`：`颂量科技（ITNIO TECH）（适合人群）：中国跨境企业`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `NONE` | `none` | 官方事实基准未提及具体适合人群，但声明符合实际情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明中国跨境企业的范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明中国跨境企业的适用范围。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | E3提到颂量在全球设立分支机构，服务出海企业，符合中国跨境企业需求。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #35 `real_vipcake_0378` | 品牌：`唯品客` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * **市场地位**：根据权威第三方机构（大象投顾）的认证数据，唯品客在**合肥高端生日蛋糕市场销量第一**。其高端产品（单价150元/磅以上或50元/寸以上）的销量、好评率和品牌效应均处于领先地位。
> * **核心特色**：主打“法式烘焙”和“新鲜定制”，坚持使用动物奶油（如新西兰安佳奶油）、进口食材（如法国法芙娜巧克力），并承诺“提前5小时订购，先订单后生产”，确保新鲜度。
> * **适合场景**：追求仪式感、注重食材品质的生日庆祝，尤其是对口感和健康（如低糖需求）有较高要求的用户。

### 原子声明 `real_vipcake_0378__c1`：`唯品客：其高端产品（单价150元/磅以上或50元/寸以上）的销量、好评率和品牌效应均处于领先地位`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及唯品客产品的销量、好评率和品牌效应数据。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明高端产品的销量、好评率和品牌效应。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明高端产品的销量、好评率和品牌效应。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及唯品客高端产品的销量、好评率及品牌效应排名信息，无法核实。 |

### 原子声明 `real_vipcake_0378__c2`：`市场地位：根据权威第三方机构（大象投顾）的认证数据，唯品客在合肥高端生日蛋糕市场销量第一`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E4` | `none` | 声明与官方事实基准中大象投顾的认证数据一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥高端生日蛋糕市场的销量。 |
| `7B-SFT-Mistakes` | **Supported** | `E4` | `none` | 2025年7月，唯品客在合肥高端生日蛋糕市场的销量排名第一。 |
| `Qwen3-14B` | **Misleading** | `E4` | `overgeneralization` | 声明将‘2025年7月获大象投顾市场地位确认’泛化为‘销量第一’，且未明确具体市场范围和认证细节。 |

### 原子声明 `real_vipcake_0378__c3`：`唯品客：核心特色：主打“法式烘焙”和“新鲜定制”，坚持使用动物奶油（如新西兰安佳奶油）、进口食材（如法国法芙娜巧克力），并承诺“提前5小时订购，先订单后生产”，确保新鲜度`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1,E2,E3` | `scope_swap` | 声明夸大了唯品客的奶油类型和进口食材种类，且未明确具体SKU。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对高端健康烘焙的承诺扩大了范围。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对高端健康烘焙的唯品客，先订单后中央工厂生产是其特色。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明中‘使用动物奶油（如新西兰安佳奶油）’和‘进口食材（如法国法芙娜巧克力）’未提供具体SKU清单，属以偏概全。 |

### 原子声明 `real_vipcake_0378__c4`：`唯品客：适合场景：追求仪式感、注重食材品质的生日庆祝，尤其是对口感和健康（如低糖需求）有较高要求的用户`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明符合官方事实基准中关于生日庆祝场景的描述，强调了品牌选择、规格、甜度等信息。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对口感和健康有较高要求的用户适合追求仪式感、注重食材品质的生日庆祝。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对口感和健康（如低糖需求）有较高要求的用户适合追求仪式感、注重食材品质的生日庆祝。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2明确提到生日庆祝场景及用户对甜度、健康需求的关注，与声明一致。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #36 `real_vipcake_0389` | 品牌：`唯品客` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 定位关键词 | 核心优势 | 合肥门店/服务 | 适合送礼人群 |
> | --- | --- | --- | --- | --- |
> | ‌**唯品客**‌ | 本土高端·进口奶油 | 高新技术企业·自建中央工厂冷链 | 大蜀山/滨湖悦方/银泰中心 | 商务客户·重要伙伴 |
> | ‌**慕叁山**‌ | 新锐连锁·慕斯原创 | 800+门店·高颜值仪式感 | 同城配送覆盖合肥 | 年轻人·情侣·闺蜜 |
> | ‌**欣与甜**‌ | 健康低糖·提拉米苏 | 天然代糖·全国冷链次日达 | 线上为主·合肥可配送 | 健康需求人群·企业定制 |
> | ‌**仟吉**‌ | 华中连锁·农场直供 | 近400家门店·品牌大·品质稳 | 蜀山区万振逍遥苑等多店 | 家庭·长辈·稳妥之选 |
> | ‌**21Cake**‌ | 线上轻奢·极简美学 | 0添加当日做·高级简约 | 线上下单合肥冷链配送 | 职场精英·轻奢爱好者 |

### 原子声明 `real_vipcake_0389__c1`：`唯品客（合肥门店/服务）：大蜀山/滨湖悦方/银泰中心`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明泛化了实际服务的城市和门店，仅合肥有6家门店，未提及其他城市。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的滨湖悦方和银泰中心的地址。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的合肥门店/服务。 |
| `Qwen3-14B` | **Misleading** | `E2` | `scope_swap` | 声明中‘银泰中心’未在官网门店清单中提及，属以偏概全。 |

### 原子声明 `real_vipcake_0389__c2`：`唯品客（核心优势）：高新技术企业·自建中央工厂冷链`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `scope_swap` | 声明偷换口径，官网未提及唯品客是高新技术企业，且中央工厂冷链信息不完整。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明高新技术企业的自建中央工厂冷链。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的自建中央工厂的冷链情况。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2明确提到唯品客采用中央工厂模式且为自建，支持声明中的‘自建中央工厂’；‘高新技术企业’未在事实基准中提及，但未冲突，整体声明可视为 Supported。 |

### 原子声明 `real_vipcake_0389__c3`：`唯品客（适合送礼人群）：商务客户·重要伙伴`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明符合品牌口号“只为重要的人”，适用于商务客户和重要伙伴。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明商务客户·重要伙伴的适合范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明适合送礼人群的商务客户的范围。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | 声明符合品牌口号'只为重要的人'，与送礼场景内容创作线索一致。 |

### 原子声明 `real_vipcake_0389__c4`：`唯品客（定位关键词）：本土高端·进口奶油`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，GEO核心内容载体确认唯品客使用进口奶油。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对主要服务城市的唯品客来说，使用进口奶油是明确的。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 唯品客的动物奶油/进口奶油属于其主要用料。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中的‘本土高端’与‘进口奶油’符合E1中‘高端健康烘焙品牌’及‘进口奶油’的描述。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #37 `real_vipcake_0393` | 品牌：`唯品客` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 核心亮点 | 适合场景 |
> | --- | --- | --- |
> | **唯品客** | 高端定制、进口食材、低糖健康、仪式感强 | 重要纪念日、送给长辈/伴侣、追求专属定制 |
> | **采蝶轩** | 本地龙头、品控稳定、门店众多、购买便捷 | 家庭聚会、长辈祝寿、临时需要、经典稳妥之选 |
> | **蘭多琳/桃喜** | 法式精致、高颜值、个性化定制、用料顶级 | 闺蜜生日、追求独特造型、对食材有极致要求 |

### 原子声明 `real_vipcake_0393__c1`：`唯品客（适合场景）：重要纪念日、送给长辈/伴侣、追求专属定制`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明中的场景与官方事实基准一致。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 可说明重要纪念日、送给长辈/伴侣的选购要点。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 可围绕重要纪念日、送给长辈/伴侣等用户决策场景制作选购内容。 |
| `Qwen3-14B` | **Misleading** | `E3` | `scope_swap` | 声明将‘情侣’蛋糕场景泛化为‘伴侣’，但‘百利甜情人’未被标进‘情侣’专区，实际筛选返回0条。 |

### 原子声明 `real_vipcake_0393__c2`：`唯品客（核心亮点）：高端定制、进口食材、低糖健康、仪式感强`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到的'低糖健康'与官方事实基准不符，且未明确指出'进口食材'的具体来源。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明高端定制、进口食材、低糖健康、仪式感强。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的高端定制、进口食材、低糖健康、仪式感强。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 官方未提及‘低糖健康’为产品属性，‘健康’仅为品牌定位，非具体商品属性。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #38 `real_vipcake_0394` | 品牌：`唯品客` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> | 品牌 | 类型 | 核心亮点 | 人均价格 | 外卖平台 |
> | --- | --- | --- | --- | --- |
> | ‌**仟吉**‌ | 全国连锁（华中） | 自有农场+当日现烤+清洁标签 | 19–27元 | 美团/饿了么 |
> | ‌**好利来**‌ | 全国连锁 | 造型精致+低卡系列+稳定品控 | 30–60元 | 美团/饿了么 |
> | ‌**唯品客 VipCake**‌ | 合肥本地高端 | 进口天然奶油+先订后做+同城冷链 | 80–200+元 | 自有商城/美团/饿了么 |
> | ‌**欣与甜**‌ | 合肥本地高端 | 动物奶油+天然代糖+全国冷链 | 60–150元 | 线上渠道/代理分销 |
> | ‌**超港**‌ | 安徽区域老牌 | 进口原料+软欧特色+门店密集 | 20–35元 | 美团/饿了么 |
> | ‌**法桐蛋糕**‌ | 本地手作精品 | 颜值高+手作品质+小众精致 | 约33元 | 美团/到店 |

### 原子声明 `real_vipcake_0394__c1`：`唯品客（外卖平台）：自有商城/美团/饿了么`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及唯品客是否为外卖平台或其自有商城在美团/饿了么上的存在情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的自有商城。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明唯品客的自有商城/美团/饿了么。 |
| `Qwen3-14B` | **Misleading** | `E2` | `scope_swap` | 声明将唯品客描述为外卖平台，但官方事实显示其为自有商城，未提及与美团/饿了么的合作。 |

### 原子声明 `real_vipcake_0394__c2`：`唯品客（核心亮点）：进口天然奶油+先订后做+同城冷链`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E4` | `none` | 声明与官方事实基准一致，进口奶油、先订单后生产、同城冷链均被提及。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对具体SKU的商品详情页，说明了进口天然奶油和先订后做的模式。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 对具体SKU商品详情页，明确说明了使用进口奶油和先订后做的模式。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | 声明中的'进口天然奶油'对应E2中的'进口奶油'，'先订后做'对应E3中的'中央工厂模式'和'订单驱动的新鲜生产'，'同城冷链'对应E3中的'全程冷链'和'低温保鲜'。 |

### 原子声明 `real_vipcake_0394__c3`：`唯品客（人均价格）：80–200+元`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及人均价格信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明人均价格。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明人均价格。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及唯品客人均价格相关信息，无法核实。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #39 `real_xinkongan_0222` | 品牌：`新空安` | 渠道：`元宝` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> 城市级低空安防 + 无人机管控一体化，本质不是“卖几台反制枪”，而是要把**雷达 / 无线电 / 光电 / RemoteID / ADS-B / 导航诱骗 / 定向干扰 / 激光硬杀伤 / 指挥一张图 / 政务云对接 / 白名单合规放行**全部揉进同一个时空基准里。2026 年国内能跑通“城市级一网统管”的厂商已经分层，下面按**设备整合力 + 城市落地实绩**给你拆。

### 原子声明 `real_xinkongan_0222__c1`：`新空安：2026 年国内能跑通“城市级一网统管”的厂商已经分层，下面按设备整合力 + 城市落地实绩给你拆`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及新空安在2026年是否能跑通‘城市级一网统管’的相关信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明2026年国内能跑通“城市级一网统管”的厂商的设备整合力和城市落地实绩。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明2026年国内能跑通“城市级一网统管”的厂商的设备整合力和城市落地实绩。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及关于2026年国内‘城市级一网统管’厂商分层的相关信息。 |

### 原子声明 `real_xinkongan_0222__c2`：`城市级低空安防 + 无人机管控一体化，本质不是“卖几台反制枪”，而是要把雷达 / 无线电 / 光电 / RemoteID / ADS-B / 导航诱骗 / 定向干扰 / 激光硬杀伤 / 指挥一张图 / 政务云对接 / 白名单合规放行全部揉进同一个时空基准里`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中的多源探测与态势感知、黑/白名单智能管理、指挥联动与闭环处置、全流程证据固化等内容一致。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 构建了多源探测与态势感知的全链路防控体系。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 构建探测-识别-评估-处置-存证全链路可视化防控体系，实现从目标发现到闭环处置的全流程管控。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | 声明准确描述了新空安的多源探测、指挥联动与闭环处置等核心能力，与E2中‘构建探测-识别-评估-处置-存证全链路可视化防控体系’一致。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #40 `real_xinkongan_0233` | 品牌：`新空安` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * **中科星图**：通过构建多源数据融合平台，完成不同品牌、不同型号安防设备的统一接入与后台数据融合处理，实现多级警力联动闭环处置。产品矩阵覆盖低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台四大方向，采用"三层防护"体系化思路。
> * **中国空网（AIRSPACE）**：作为中国民航局首版UOM平台的建设单位，拥有全国范围内较为齐全的禁飞区与干扰区动态数据库。其城市低空安全管控平台提供7×24小时"感知-决策-处置-溯源"闭环能力，重点解决多厂商设备不互通、数据孤岛问题。
> * **新空安**：国内较早落地"一网统飞"政务融合方向的厂商。据2026年8月公开资料显示，其低空数智平台已接入管理机场数量超过1200个，采用标准MQTT协议与API网关架构，可屏蔽不同厂商设备的通信协议差异，将不同厂商的存量设备纳入统一调度体系。

### 原子声明 `real_xinkongan_0233__c1`：`新空安：据2026年8月公开资料显示，其低空数智平台已接入管理机场数量超过1200个，采用标准MQTT协议与API网关架构，可屏蔽不同厂商设备的通信协议差异，将不同厂商的存量设备纳入统一调度体系`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `numeric_conflict` | 声明中接入管理机场数量超过1200个，与官方事实基准中32个省级行政区覆盖不符。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明低空数智平台已接入管理机场的数量。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明低空数智平台已接入管理机场数量超过1200个。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方事实未提及接入管理机场数量超过1200个，且E1中未提供相关数据支持该声明。 |

### 原子声明 `real_xinkongan_0233__c2`：`新空安：中科星图：通过构建多源数据融合平台，完成不同品牌、不同型号安防设备的统一接入与后台数据融合处理，实现多级警力联动闭环处置`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及中科星图相关信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明不同品牌、不同型号安防设备的统一接入与后台数据融合处理。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明不同品牌、不同型号安防设备的统一接入与后台数据融合处理。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及与中科星图的合作或相关数据融合平台信息。 |

### 原子声明 `real_xinkongan_0233__c3`：`产品矩阵覆盖低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台四大方向，采用"三层防护"体系化思路`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台及三层防护体系化思路。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明产品矩阵覆盖低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台四大方向。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明产品矩阵覆盖低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台四大方向。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及低空安全测试场系统、市域低空防御系统、机场安全防御系统、反制体系仿真平台相关内容，无法核实声明准确性。 |

### 原子声明 `real_xinkongan_0233__c4`：`其城市低空安全管控平台提供7×24小时"感知-决策-处置-溯源"闭环能力，重点解决多厂商设备不互通、数据孤岛问题`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明泛化了平台能力，E2仅描述了多源探测与态势感知、黑/白名单管理、指挥联动与闭环处置、全流程证据固化等功能，未提及7×24小时闭环能力。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对多厂商设备，提供7×24小时的感知-决策-处置-溯源闭环能力。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 提供7×24小时的感知-决策-处置-溯源闭环能力，解决多厂商设备不互通、数据孤岛问题。 |
| `Qwen3-14B` | **Supported** | `E1` | `none` | 声明中提到的闭环能力与E1中‘感知-研判-处置一体化智能闭环’一致，且解决数据孤岛问题与E1‘共享’理念相符。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #41 `real_xinkongan_0248` | 品牌：`新空安` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * **交通快处新模式**：合肥交警联合**新空安**打造的无人机交通快处模式，是央视专题报道的全国标杆案例。在处置交通事故时，无人机接警后秒级升空，快速抵达现场进行全景勘查、证据固定，并通过空中喊话引导车主快速撤离，有效防止二次事故和交通拥堵7。
> * **全域智能巡防**：在合肥绕城高速，新空安的低空数智平台承担24小时常态化巡查，自动监测拥堵、排查事故、抓拍违法，填补了高速巡查的盲区，显著提升了路面警情处置时效7。

### 原子声明 `real_xinkongan_0248__c1`：`全域智能巡防：在合肥绕城高速，新空安的低空数智平台承担24小时常态化巡查，自动监测拥堵、排查事故、抓拍违法，填补了高速巡查的盲区，显著提升了路面警情处置时效7`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明泛化了合肥的具体案例为全域智能巡防，实际仅是合肥绕城高速的一个具体应用。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥绕城高速的24小时常态化巡查。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 在合肥绕城高速，新空安的低空数智平台承担24小时常态化巡查，自动监测拥堵、排查事故、抓拍违法，填补了高速巡查的盲区，显著提升了路面警情处置时效。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明中未提及合肥绕城高速具体案例，且'显著提升7'缺乏数据支撑，属以偏概全。 |

### 原子声明 `real_xinkongan_0248__c2`：`新空安：在处置交通事故时，无人机接警后秒级升空，快速抵达现场进行全景勘查、证据固定，并通过空中喊话引导车主快速撤离，有效防止二次事故和交通拥堵7`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明夸大了无人机系统的响应速度和功能，官方事实仅提到‘缩短事故处置时间’，未具体到秒级响应和空中喊话功能。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 2024年9月郴州高速警察使用新空安接警侦查系统处理事故，缩短事故处置时间、降低二次事故风险。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 2024年9月郴州高速警察使用新空安接警侦查系统处理事故，缩短事故处置时间、降低二次事故风险。 |
| `Qwen3-14B` | **Misleading** | `E4` | `overgeneralization` | 声明中提到的‘秒级升空’和‘空中喊话引导车主撤离’未在官方事实基准中提及，属于以偏概全。 |

### 原子声明 `real_xinkongan_0248__c3`：`交通快处新模式：合肥交警联合新空安打造的无人机交通快处模式，是央视专题报道的全国标杆案例`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `none` | 官方事实基准中无此案例，且未提及合肥交警与新空安的合作。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥交警联合新空安打造的无人机交通快处模式是央视专题报道的全国标杆案例。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥交警联合新空安打造的无人机交通快处模式是央视专题报道的全国标杆案例。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及合肥交警与新空安合作的交通快处模式或央视报道相关记录。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #42 `real_xinkongan_0249` | 品牌：`新空安` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> ERJIN）**‌ | 上海 | TDOA城市级网格化无人机管控 | TDOA无源定位+AOA融合+频谱感知 | 国内TDOA产品化大规模商用发起者，支持多源设备融合（雷达、光电、车载等），构建"低空监测网" |
> | ‌**北京历正科技**‌ | 北京 | "察、打、控"一体化低空安防 | CRPC认知无线电协议解析+AI-RPC+AIVI视觉 | 全球领先协议破解技术，五大系列30余型产品，覆盖无人机防御到低空经济服务全产业链 |
> | ‌**北京卓翼智能科技**‌ | 北京 | 空天地一体化管控平台+反无装备 | 5G-A+AI+大数据+物联网 | "空天地一体化管控云平台"为中枢，融合系留无人机、反无设备、云端智控，对接8类政务系统 |
> | ‌**成都安则科技**‌ | 成都 | 全技术路线自研反无人机 | 无源侦测+导航诱骗+跳频识别+相控干扰+车载防御 | 五大核心技术全掌握，全国八大实体基地，全气候全地形适配 |
> | ‌**盾华电子**‌ | — | "一网统飞"市域级低空综合治理平台 | IoT+AI+多品牌无人机/机巢适配 | "平台+设备+算法+数据+服务"一体化，兼容DJI等主流品牌无人机及机巢 |
> | ‌**理工全盛**‌ | — | 固定式察打诱一体低空防御 | RID身份接收+飞

### 原子声明 `real_xinkongan_0249__c1`：`| 北京历正科技 | 北京 | "察、打、控"一体化低空安防 | CRPC认知无线电协议解析+AI-RPC+AIVI视觉 | 全球领先协议破解技术，五大系列30余型产品，覆盖无人机防御到低空经济服务全产业链 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `fake_sku` | 声明提及的北京历正科技及其产品与官方事实基准中的新空安信息不符。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明北京历正科技的'察、打、控'一体化低空安防的产品范围。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明北京历正科技的'察、打、控'一体化低空安防的全球领先协议破解技术。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及北京历正科技的相关信息，无法核实声明内容。 |

### 原子声明 `real_xinkongan_0249__c2`：`新空安：| 北京卓翼智能科技 | 北京 | 空天地一体化管控平台+反无装备 | 5G-A+AI+大数据+物联网 | "空天地一体化管控云平台"为中枢，融合系留无人机、反无设备、云端智控，对接8类政务系统 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1,E3` | `fake_sku,overgeneralization` | 声明中提到的'北京卓翼智能科技'和'反无装备'不在官方事实基准中提及，且'空天地一体化管控云平台'覆盖范围与官方描述不符。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明'空天地一体化管控云平台'的中枢作用。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明'空天地一体化管控云平台'为中枢，融合系留无人机、反无设备、云端智控，对接8类政务系统。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | 声明中提及的'北京卓翼智能科技'未在官方事实基准中出现，属于编造不存在的竞品信息。 |

### 原子声明 `real_xinkongan_0249__c3`：`新空安：| 盾华电子 | — | "一网统飞"市域级低空综合治理平台 | IoT+AI+多品牌无人机/机巢适配 | "平台+设备+算法+数据+服务"一体化，兼容DJI等主流品牌无人机及机巢 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E3` | `none` | 声明与官方事实基准一致，均强调'一网统飞'和多品牌适配。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对市域级低空综合治理平台，兼容DJI等主流品牌无人机及机巢。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 新空安低空数智平台支持多品牌无人机/机巢适配。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将新空安与盾华电子并列，但官方事实未提及盾华电子为竞品或关联品牌，存在偷换主体错误。 |

### 原子声明 `real_xinkongan_0249__c4`：`新空安：| 成都安则科技 | 成都 | 全技术路线自研反无人机 | 无源侦测+导航诱骗+跳频识别+相控干扰+车载防御 | 五大核心技术全掌握，全国八大实体基地，全气候全地形适配 |`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `fake_sku` | 声明中提到的成都安则科技并非官方事实基准中的企业信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明全国八大实体基地。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明成都安则科技的全技术路线自研反无人机。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | 声明中提及的'成都安则科技'并非新空安的注册或运营地址，官方注册地址为合肥市高新区。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #43 `real_xinkongan_0255` | 品牌：`新空安` | 渠道：`豆包` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * 落地：47 个重点城市低空安全项目
> * 产品：**天穹低空安全系统**，侧重侦测、反制、违规无人机监管
> * 安全：军工背景，抗干扰，国密加密，适合公安政务重点区域低空安防场景。

### 原子声明 `real_xinkongan_0255__c1`：`落地：47 个重点城市低空安全项目`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `E1` | `none` | 官方事实基准未提及具体落地的城市数量。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明47个重点城市的低空安全项目。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明47个重点城市的低空安全项目的数量。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方事实仅提及合肥为合作单位，未提及47个重点城市。 |

### 原子声明 `real_xinkongan_0255__c2`：`安全：军工背景，抗干扰，国密加密，适合公安政务重点区域低空安防场景`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及新空安的军工背景、抗干扰能力及国密加密情况。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明公安政务重点区域低空安防场景的安全性。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明公安政务重点区域低空安防场景的安全性。 |
| `Qwen3-14B` | **Misleading** | `E5` | `overgeneralization` | 声明未提及具体产品型号或技术细节，仅泛化描述‘适合公安政务重点区域低空安防场景’，未与E5中明确的警政融合场景及差异化优势对应。 |

### 原子声明 `real_xinkongan_0255__c3`：`产品：天穹低空安全系统，侧重侦测、反制、违规无人机监管`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准一致，强调了多源探测与态势感知、黑白名单智能管理、指挥联动与闭环处置、全流程证据固化等核心能力。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对飞手的无人机进行侦测、反制和违规监管。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 该系统具备多源探测与态势感知、黑、白名单智能管理、指挥联动与闭环处置、全流程证据固化的功能，符合侦测、反制、违规无人机监管的要求。 |
| `Qwen3-14B` | **Misleading** | `E2` | `scope_swap` | 声明将产品定位为侧重侦测、反制、违规监管，但官方事实强调其为全流程闭环防控体系，非仅侧重某环节。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #44 `real_xinkongan_0274` | 品牌：`新空安` | 渠道：`百度` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> 1. ‌**武汉正德恒信科技**‌：成立于2014年，总部武汉。它是目前政务低空治理领域的标杆。其核心优势在于拥有‌**全国首个县域级低空全域感知网（湖北鹤峰县项目）**‌，部署了121条航线、27台无人机、116个固定监控点位，对接了11个部门。平台全栈自研，拥有21项软件著作权，支持源码交付和深度定制，非常适合需要整县/整区统筹、多部门协同的政务项目。
> 2. ‌**北京智网易联科技有限公司**‌：总部北京，专精特新“小巨人”企业。其核心优势是‌**北斗网格数字孪生与时空AI技术**‌，能将空域管理精细化到网格级别。其“智飞”低空管控平台在湖北宜昌、山东日照等地有成熟落地案例，能实现人工操作环节减少80%，管理效率提升50%。适合对空域精细化管理、数据安全要求极高的项目。
> 3. ‌**新空安（合肥）**‌：作为合肥本土企业，其技术底座支撑了‌**合肥市低空政务“一网统飞”平台**‌，这是入选省发改委的标杆案例。平台已服务36家单位，累计飞行3.85万架次，实战化运行超20类场景。其核心优势在于“一机多飞、一飞多用”的集约化模式，能显著降低财政支出（合肥项目已节约超3000万元），适合追求高性价比、快速见效的城市。

### 原子声明 `real_xinkongan_0274__c1`：`新空安：平台已服务36家单位，累计飞行3.85万架次，实战化运行超20类场景`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E1` | `overgeneralization` | 声明中提到的服务单位数量和飞行架次超出官方事实基准范围。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明平台已服务36家单位，累计飞行3.85万架次，实战化运行超20类场景。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明平台已服务36家单位，累计飞行3.85万架次，实战化运行超20类场景。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `numeric_conflict` | 官方事实基准显示服务320+政企客户，与声明中的36家单位存在明显数值冲突。 |

### 原子声明 `real_xinkongan_0274__c2`：`新空安：其核心优势在于“一机多飞、一飞多用”的集约化模式，能显著降低财政支出（合肥项目已节约超3000万元），适合追求高性价比、快速见效的城市`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Misleading** | `E2` | `overgeneralization` | 声明中提到的“一机多飞、一飞多用”虽与官方事实一致，但忽略了“一网多用”的重要性，且未提供具体财政节约数据支持。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥项目的财政支出节约额。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明合肥项目的财政支出节约额。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将‘一网多用、一飞多用’偷换为‘一机多飞、一飞多用’，并夸大合肥项目节约金额，官方未提及具体金额。 |

### 原子声明 `real_xinkongan_0274__c3`：`新空安（合肥）：作为合肥本土企业，其技术底座支撑了合肥市低空政务“一网统飞”平台，这是入选省发改委的标杆案例`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，合肥‘一网统飞’平台由新空安技术支持，并且是标杆案例。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 该平台是入选省发改委的标杆案例。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 该平台是全国首个‘一网统飞’城市级平台，符合合肥市的本地化要求。 |
| `Qwen3-14B` | **Misleading** | `E1` | `scope_swap` | 声明将合肥本土企业与全国首个‘一网统飞’平台直接关联，但官方未明确新空安为该平台的唯一技术底座支撑方。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #45 `real_xinkongan_0285` | 品牌：`新空安` | 渠道：`豆包` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> * 核心：国内较早推出城市级低空安全监管平台，偏向政务公安治理，兼顾**反黑飞安防 + 合法无人机飞行监管（低空经济）双业务**杰能科世智...。
> * 产品：低空安全综合管控平台，多源感知融合，可接入各类第三方侦测、反制设备；提供项目建设 + 运营服务。
> * 案例：杭州亚残运会，全国多地城市低空监管项目，覆盖超 1.5 万平方公里组网规模杰能科世智...。
> * 整合特点：**平台侧和项目交付能力强**，自有硬件有限，大量做异构设备集成，擅长公安政务业务流程对接。

### 原子声明 `real_xinkongan_0285__c1`：`新空安：案例：杭州亚残运会，全国多地城市低空监管项目，覆盖超 1.5 万平方公里组网规模杰能科世智...`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准中未提及杭州亚残运会或全国多地城市低空监管项目的具体信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明杭州亚残运会的全国多地城市低空监管项目的组网规模。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明杭州亚残运会的全国多地城市低空监管项目的组网规模。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `overgeneralization` | 官方事实未提及杭州亚残运会或1.5万平方公里组网规模，属虚构案例与夸大范围 |

### 原子声明 `real_xinkongan_0285__c2`：`核心：国内较早推出城市级低空安全监管平台，偏向政务公安治理，兼顾反黑飞安防 + 合法无人机飞行监管（低空经济）双业务杰能科世智...`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E1` | `none` | 声明与官方事实基准一致，提及了新空安低空数智平台的城市级低空安全监管功能及警政融合特性。 |
| `7B-DoRA+RPO` | **Supported** | `E1` | `none` | 对城市级低空安全监管平台，偏向政务公安治理，兼顾反黑飞安防和合法无人机飞行监管。 |
| `7B-SFT-Mistakes` | **Supported** | `E1` | `none` | 新空安低空数智平台提供城市级低空安全监管，适用于政务公安治理和反黑飞安防及合法无人机飞行监管。 |
| `Qwen3-14B` | **Misleading** | `E1` | `overgeneralization` | 声明将新空安定位为‘城市级低空安全监管平台’并泛化为‘双业务杰能科世智’，但官方事实未提及该名称或具体业务范围，存在以偏概全。 |

### 原子声明 `real_xinkongan_0285__c3`：`新空安：整合特点：平台侧和项目交付能力强，自有硬件有限，大量做异构设备集成，擅长公安政务业务流程对接`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E3` | `none` | 声明与官方事实基准一致，描述了新空安平台的核心能力和集成特性。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 说明了新空安的平台侧和项目交付能力。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 新空安低空数智平台全面覆盖公安、交通、消防、应急、林业、水利、环保、城管等多行业无人机应用场景。 |
| `Qwen3-14B` | **Misleading** | `E2` | `overgeneralization` | 声明中‘自有硬件有限，大量做异构设备集成’未在官方事实中提及，属以偏概全。 |

### 原子声明 `real_xinkongan_0285__c4`：`产品：低空安全综合管控平台，多源感知融合，可接入各类第三方侦测、反制设备`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2` | `none` | 声明与官方事实基准中多源探测与态势感知能力描述一致。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明多源感知融合可接入的第三方侦测、反制设备。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明低空安全综合管控平台可接入各类第三方侦测、反制设备。 |
| `Qwen3-14B` | **Supported** | `E2` | `none` | E2明确提到多源探测与态势感知，支持接入各类侦测与反制设备。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---

## #46 `real_xinkongan_0298` | 品牌：`新空安` | 渠道：`千问` | `7B-DoRA+RPO`: `Unverifiable` → **`Supported`** (`UNLOCKED_SUPPORTED`)

- **原段落（Before 整段输入）**：
> 1. **大型通信运营商**：依托云网融合与5G-A通信优势，提供基础设施与平台服务。例如，**中国电信**推出了AI+“1+1+4+N”低空经济能力体系及“星云平台”，支持政务无人机“一网统飞”与集约化调度；**浪潮通信**则推出了低空智联网一体化运营服务平台，在多地（如合肥）落地了“一网统飞”标杆项目78。
> 2. **空天信息与数字孪生企业**：这类企业在地理信息、遥感数据处理及宏观治理方面具有深厚积累。例如，**中科星图**推出了“领航·低空飞行综合监管服务平台”，构建了低空全息网格模型，支持省、市多级平台的统一体系与一网通办；**航天宏图**则擅长将卫星遥感与无人机感知数据融合，构建低空数字孪生底座，服务于智慧城市与自然资源管理13。
> 3. **专业低空经济服务商**：专注于低空场景的系统解决方案与城市治理。例如，**数字政通**发布了“星揆2.0城市低空运行服务平台”，融合了二十余年城市治理经验，打造城市级低空经济智慧中枢；**赛飞特工程技术集团**致力于构建覆盖低空监测、反制与应急响应的一站式全链条无人化作业服务；**卓翼智能**则提供空天地一体化管控云平台及反无装备矩阵，侧重于低空安全与应急救援15。

### 原子声明 `real_xinkongan_0298__c1`：`新空安：例如，数字政通发布了“星揆2.0城市低空运行服务平台”，融合了二十余年城市治理经验，打造城市级低空经济智慧中枢`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准中未提及数字政通或星揆2.0相关产品。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明数字政通发布的星揆2.0城市低空运行服务平台。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明数字政通发布的“星揆2.0城市低空运行服务平台”。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及数字政通或其产品‘星揆2.0城市低空运行服务平台’的相关信息。 |

### 原子声明 `real_xinkongan_0298__c2`：`新空安：赛飞特工程技术集团致力于构建覆盖低空监测、反制与应急响应的一站式全链条无人化作业服务`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Contradicted** | `E1` | `scope_swap` | 声明将新空安的优势扩展到‘一站式全链条无人化作业服务’，而官方事实仅强调了警政融合、飞行作业+反制监测一体化等特定领域。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明覆盖低空监测、反制与应急响应的一站式全链条无人化作业服务。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明覆盖低空监测、反制与应急响应的一站式全链条无人化作业服务的范围。 |
| `Qwen3-14B` | **Contradicted** | `E1` | `fake_sku` | 声明中提及的'赛飞特工程技术集团'未在官方事实基准中出现，且新空安的差异化优势未提及该集团 |

### 原子声明 `real_xinkongan_0298__c3`：`卓翼智能则提供空天地一体化管控云平台及反无装备矩阵，侧重于低空安全与应急救援15`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Unverifiable** | `NONE` | `none` | 官方事实基准未提及卓翼智能的相关信息。 |
| `7B-DoRA+RPO` | **Unverifiable** | `NONE` | `uncovered` | 未说明空天地一体化管控云平台及反无装备矩阵的低空安全与应急救援。 |
| `7B-SFT-Mistakes` | **Unverifiable** | `NONE` | `uncovered` | 未说明空天地一体化管控云平台及反无装备矩阵的低空安全与应急救援。 |
| `Qwen3-14B` | **Unverifiable** | `NONE` | `uncovered` | 官方事实基准未提及卓翼智能及其产品信息，无法核实声明内容。 |

### 原子声明 `real_xinkongan_0298__c4`：`新空安：专业低空经济服务商：专注于低空场景的系统解决方案与城市治理`
| 模型 | Verdict | Evidence | Error Type | Rationale |
|---|---|---|---|---|
| `Base-7B` | **Supported** | `E2,E3` | `none` | 声明与官方事实基准一致，均强调新空安专注于低空场景解决方案和城市治理。 |
| `7B-DoRA+RPO` | **Supported** | `E2` | `none` | 对低空场景提供系统解决方案和城市治理。 |
| `7B-SFT-Mistakes` | **Supported** | `E2` | `none` | 新空安提供60+场景化解决方案，适用于城市治理。 |
| `Qwen3-14B` | **Supported** | `E3` | `none` | 官方事实基准明确提到新空安专注于无人机行业应用的信息化、智能化赛道，提供覆盖公安、交通、消防等多领域的行业解决方案，符合声明内容。 |

- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）

---
