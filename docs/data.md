# Data Dictionary

1. What Raw Data Looks Like
    - [Payments](#payments)
    - [Contracts](#contracts)
    - [Business Calendar](#business-calendar)
2. Cleaning the Data
3. Normalizing the Data
4. Denormalizing the Data

## Raw Data
This exercise uses three separate data sources.

### Socrata Open-Data API (SODA3)
- [Documentation](https://dev.socrata.com/docs/queries/)

Throughout this project, all authorization with SODA3 APIs will use token verifcation.
An API token must be stored in the environemnt variable `API_TOKEN` before any ingestion run, or otherwise described in a top level `.env` file.

All SODA3 APIs may optionally include the following synthetic fields:
| Field | Form | Null? | Repeated? | Purpose |
|---|---|---|---|---|
| `:id`             | Text          | - | - | Socrata internal identifier |
| `:created_at`     | Date Only     | - | Y | When record was created |
| `:updated_at`     | Date Only     | - | Y | When record was last updated |
| `:version`        | Text          | - | - | ??? |

### Payments
- [Endpoint](https://data.cityofchicago.org/api/v3/views/s4vu-giwb/query.json)
- [Documentation](https://dev.socrata.com/foundry/data.cityofchicago.org/s4vu-giwb)

This is one of two data sources about city spending in Chicago. This API exposes all payment records from 1996 to present through a [SODA3 API](#socrata-open-data-api-soda3).

##### Query
```sh
# Selects the first 20 payments sequentially by check date
curl -X POST \
    --header "X-App-Token: $API_TOKEN" \
    --json '{
    "query": "SELECT * ORDER BY 'check_date'",
    "page": {
        "pageNumber": 1,
        "pageSize": 20
    },
    "includeSynthetic": true
}' 'https://data.cityofchicago.org/api/v3/views/s4vu-giwb/query.json'
```

##### Response
```json
[
    {
        "voucher_number": "PV91239120574",
        "amount": "1584.83",
        "check_date": "01/02/2024",
        "contract_number": "DV",
        "vendor_name": "OVERDRIVE INC",
        ":id": "row-jiig_drpv.uh8w",
        ":version": "rv-wgjv_6ypr_dra8",
        ":created_at": "2026-10-08T14:07:12.268Z",
        ":updated_at": "2026-10-08T14:07:12.268Z"
    },
    
    // ...
    
    {
        "voucher_number": "PV59235900401",
        "amount": "1727.5",
        "check_date": "01/02/2024",
        "contract_number": "DV",
        "vendor_name": "NATIONAL FIRE PROTECTION ASSOCIATION",
        ":id": "row-tu7b.grvi~a7uz",
        ":version": "rv-3bxy_qhxb_s5st",
        ":created_at": "2026-10-08T14:07:12.268Z",
        ":updated_at": "2026-10-08T14:07:12.268Z"
    }
]
```

##### Fields
| Field | Form | %Null | %Repeated | Purpose |
|---|---|---|---|---|
| `department_name` | Text | 60.61% | 100.00% | Name of city department responsible for payment |
| `contract_number` | Text;<br>Several formats | - | 92.56% | Identifier for the associated contract |
| `vendor_name`     | Text | - | 90.75% | Name of vendor receiving payment |
| `amount`          | Decimal(12, 2);<br>May be negative | - | 57.63% | Dollar amount of the payment |
| `check_date`      | Date Only | - | 100.00% | When check was issued for payment |
| `voucher_number`  | Text | 24.36% | 17.74% | ??? |

##### Problems
| Field | Problem | Step |
|---|---|---|
| `department_name` | Inconsistent naming convention with contract | Rename to `department` |
| `contract_number` | 'DV' contracts have no associated contract | Replace with NULL |
| `vendor_name` | Inconsistent usage of symbols | Replace all symbols with spaces |
| `vendor_name` | Inconsistent spacing | Replace all whitespace with a single space |
| `vendor_name` | Inconsistent names for the same vendor | ??? |
| `amount` | Received as string | Read as a decimal number |
| `check_date` | Some dates represented as only years | Store year separately, replace incomplete date with NULL |

### Contracts
- [Endpoint](https://data.cityofchicago.org/api/v3/views/rsxa-ify5/query.json)
- [Documentation](https://dev.socrata.com/foundry/data.cityofchicago.org/rsxa-ify5)

This is the second data source about city spending in Chicago, also served by a [SODA3 API](#socrata-open-data-api-soda3).

The documentation list the following special considerations:
- Purchase Order/Contract Numbers that begin with alpha characters identify records imported from legacy systems.
- Some records where the Contract Type is "COMPTROLLER-OTHER" are ordinance-based agreements and may have start dates earlier than 1993.
- If the contract Award Amount is $0, the contract is not cancelled, and the contract is a blanket contract, then the contract award total *Depends Upon Requrements*. A Depends Upon Requirements contract is an indefinite quantities contract in which the City places orders as needed and the vendor is not guaranteed any particular contract award amount.
- Only blanket contracts (contracts for repeated purchases) have FMPS end dates. Standard contracts terminate upon completion and acceptance of all deliverables. These dates are tracked outside of FMPS.
- Some contracts are modified to delete scope and money from a contract. These reductions are indicated by negative numbers in the Award Amount field of this dataset.

##### Fields
| Field | Form | %Null | %Repeated | Purpose |
|---|---|---|---|---|
| `purchase_order_contract_number` | Text | - | 70.12% | Identifier for a contract |
| `revision_number` | Text | - | 90.64% | Identifier for a specific revision on a contract |
| `purchase_order_description` | Text;<br> May be null | 1.48% | 88.33% | Descriptive name of a contract |
| `specification_number` | Text | 6.45% | 84.39% | ??? |
| `contract_type` | Text | 23.62% | 100.00% | Type of contract with optional subtype |
| `procurement_type` | Text | 70.48% | 100.00% | ??? |
| `department` | Text | 5.69% | 100.00% | City department responsible for contract |
| `award_amount` | Decimal(15,2) | - | 66.32% | Amount added to contract on revision |
| `vendor_id` | Text | - | 97.01% | ID of contracting vendor |
| `vendor_name` | Text | - | 0.00% | 97.15% | Name of contracting vendor |
| `address_1` | Text | 0.47% | 97.35% | First line of street address of contracting vendor |
| `address_2` | Text | 89.44% | 98.07% | Second line of street address of contracting vendor |
| `city` | Text | 0.54% | 99.82% | City of contracting vendor |
| `state` | Text | 0.01% | 100.00% | State of contracting vendor |
| `zip` | Text | 1.12% | 99.51% | ZIP Code of contracting vendor |
| `start_date` | Date only | 35.00% | 97.83% | When contract begins |
| `end_date` | Date only | 35.39% | 97.83% | When contract ends |
| `approval_date` | Date only | 0.01% | 99.83% | When contract was approved |
| `contract_pdf` | Text | 62.93% | 0.09% | URL to contract document |

##### Problems
| Field | Problem | Step |
| `purchase_order_contract_number` | Inconsistent naming convention with payment | Rename to `contract_id` |
| `department` | Inconsistent usage of symbols | Replace all symbols with spaces |
| `department` | Inconsistent spacing | Replace all whitespace with a single space |
| `department` | Inconsistent names for the same department | Remove variants of phrases |

#### Example
##### Query
```sh
# Selects the first 20 contracts sequentially by approval
curl -X POST \
    --header "X-App-Token: $API_TOKEN" \
    --json '{
    "query": "SELECT * ORDER BY 'approval_date",
    "page": {
        "pageNumber": 1,
        "pageSize": 20
    },
    "includeSynthetic": true
}' 'https://data.cityofchicago.org/api/v3/views/s4vu-giwb/query.json'
```

##### Response
```json
[
    {
        "purchase_order_description": "CDPH-RW-PA: Healthcare Access - Medical Case Management PO 94395 AIDS FOUNDATION OF CHICAGO",
        "purchase_order_contract_number": "94395",
        "revision_number": "19",
        "specification_number": "863869",
        "contract_type": "DELEGATE AGENCY",
        "start_date": "2019-03-01T00:00:00.000",
        "end_date": "2026-10-31T00:00:00.000",
        "approval_date": "2026-10-06T00:00:00.000",
        "department": "CHICAGO DEPARTMENT OF PUBLIC HEALTH",
        "vendor_name": "AIDS FOUNDATION OF CHICAGO|CLEANED-UP",
        "vendor_id": "92395803E",
        "address_1": "200 W JACKSON BLVD # 2200",
        "city": "CHICAGO",
        "state": "IL",
        "zip": "60606",
        "award_amount": "0",
        "procurement_type": "RFP",
        ":id": "row-6hqg_z4kv_68di",
        ":version": "rv-sp4q~4dqg-tmjp",
        ":created_at": "2026-10-08T14:54:41.364Z",
        ":updated_at": "2026-10-08T14:54:41.364Z"
    },
    
    // ...

    {
        "purchase_order_description": "CDPH-IMMNZTN: 291772 Illinois Chapter American Academy of Pediatrics",
        "purchase_order_contract_number": "367296",
        "revision_number": "0",
        "specification_number": "1300130",
        "contract_type": "DELEGATE AGENCY",
        "approval_date": "2026-09-29T00:00:00.000",
        "department": "CHICAGO DEPARTMENT OF PUBLIC HEALTH",
        "vendor_name": "ILLINOIS CHAPTER AMERICAN ACADEMY OF PEDIATRICS",
        "vendor_id": "105519608Z",
        "address_1": "310 S PEORIA ST",
        "city": "CHICAGO",
        "state": "IL",
        "zip": "60607",
        "award_amount": "175000",
        ":id": "row-578w-jh8c.ygaq",
        ":version": "rv-ywfr.mmjg-hihm",
        ":created_at": "2026-10-08T14:54:41.364Z",
        ":updated_at": "2026-10-08T14:54:41.364Z"
    }
]
```

### ZIP Codes
- [Source](https://www.unitedstateszipcodes.org/)

This data is largely static and only available as a single large CSV. Because of this, the data cannot be sourced during ingestion and has been downloaded and cleaned beforehand. The cleaned data is located at [data/zip_code.csv].

Cleaning steps taken are described below.

##### Fields
| Field | Form | Purpose |
|---|---|---|
| `zip` | Text | 5-digit identifier for a city or region |
| `city` | Text | Primary city associated with a ZIP code |
| `state` | Text | State associated with a ZIP code |

##### Problems
| Field | Problem | Step |
| `zip` | Missing leading zeros | Format as a string with %05d |
| `city` | Read as `primary_city`;<br>Inconsistent naming convention with contract | Rename to `city` |
| `city` | Inconsistent case convention with contract | Convert to uppercase |
| 12 more columns | Irrelevant data | Drop columns |

In the future, I would prefer to source ZIP codes from the [USPS API](https://developers.usps.com/addressesv3) as another step during ingestion.

### Business Calendar
- Sourced from private repository

This data is largely static and only available as a single large CSV. Because of this, the data cannot be sourced during ingestion and has been downloaded and cleaned beforehand. The cleaned data is located at [data/business_calendar.csv].