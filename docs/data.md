# Data Dictionary

1. What Raw Data Looks Like
    - [Payments](#payments)
    - [Contracts](#contracts)
    - [ZIP Codes](#zip-code)
    - [Business Calendar](#business-calendar)
2. Cleaning the Data
3. Normalizing the Data
4. Denormalizing the Data

## Raw Data
Data for this exercise is sourced from four different endpoints.
Each endpoint yields a semi-structured JSON payload. This section describes, including any considerations around ingesting the data.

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
| `department_name` | Text | 60.63% | 99.99% | Name of city department responsible for payment |
| `contract_number` | Text;<br>Several formats | - | 87.31% | Identifier for the associated contract |
| `vendor_name`     | Text | - | 84.28% | Name of vendor receiving payment |
| `amount`          | Decimal(12, 2);<br>May be negative | - | 48.32% | Dollar amount of the payment |
| `check_date`      | Date Only | - | 99.75% | When check was issued for payment |
| `voucher_number`  | Text | 24.37% | 33.74% | ??? |

##### Problems
| Field | Problem | Step |
|---|---|---|
| `contract_number` | 'DV' contracts have no associated contract | Replace with NULL |
| `vendor_name` | Inconsistent usage of symbols | Replace all symbols with spaces |
| `vendor_name` | Inconsistent spacing | Replace all whitespace with a single space |
| `vendor_name` | Inconsistent names for the same vendor | ??? |
| `amount` | Received as string | Read as a decimal number |
| `check_date` | Some dates represented as only years | Store year separately, replace incomplete dates with NULL |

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

#### Fields
| Field | Form | %Null | %Repeated | Purpose |
|---|---|---|
| `purchase_order_contract_number` | Text | - | 52.10% | Identifier for a contract |
| `revision_number` | Integer | - | 90.53% | Identifier for a specific version of a contract |
| `purchase_order_description` | Text;<br> May be null | 1.48% | 80.07% | Descriptive name of a contract |
| `specification_number`           | Integer | 6.45% | 78.17% | ??? |
| `contract_type`                  | Text;<br>20 distinct | 23.62% | 99.97% | One of 20 values |
| `start_date`                     | Date only           | When the contract begins; may be null |
| `end_date`                       | Date only           | When the contract ends; may be null |
| `approval_date`                  | Date Only           | When the contract was approved |
| `department`                     | Text                | City department responsible for this contract; may be null |
| `award_amount`                   | Currency            | Total amount awarded for this contract; between -999 999. 99 |
| `vendor_id`                      | Text                | Unique identifier of the vendor subject to this contract |
| `vendor_name`                    | Text                | Name of the vendor subject to this contract; transitive dependency on vendor |
| `address_1`                      | Text                | Street address of the vendor subject to this contract; transitive dependency on vendor; may be null |
| `address_2`                      | Text                | Street address of the vendor subject to this contract; transitive dependency on vendor; may be null |
| `city`                           | Text                | City of the vendor subject to this contract; transitive dependency on vendor |
| `state`                          | Text                | State code of the vendor subject to this contract; transitive dependency on vendor |
| `zip`                            | Integer             | ZIP code of the vendor subject to this contract; transitive dependency on vendor; may be null |
| `procurement_type`               | Text                | One of 7 values; may be null |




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
[https://tools.usps.com/zip-code-lookup.htm?lang=en]

### Business Calendar
Todo after we get the endpoint.
