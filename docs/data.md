# What does a response look like
## Payment
{
    "vendor_name": "MOORE LANDSCAPES LLC"
    "voucher_number": "PV84248442063",
    "amount": "45111.74",
    "check_date": "01/17/2025",
    "department_name": "CHICAGO DEPARTMENT OF TRANSPORTATION",
    "contract_number": "176643",
}

## Contract
{
    "purchase_order_contract_number": "197590",
    "revision_number": "2",
    "contract_type": "DELEGATE AGENCY",
    "approval_date": "2023-01-03T00:00:00.000",
    "department": "DEPARTMENT OF FAMILY AND SUPPORT SERVICES",
    "vendor_name": "ASPIRA, INC. OF ILLINOIS",
    "vendor_id": "40445015H",
    "zip": "60647",
    "award_amount": "-634.2"
}

# What cleaning needs to be done
Enforce data types for all columns.
Normalize string columns: vendor_name, department, contract_type.

Vendors are stored on both.
Contracts do not store a Vendor ID.
Associated columns: vendor_id, vendor_name, zip?.

Departments are stored on both.
Associated columns: vendor_id?, department / department_name, zip?.

Determine if departments are associated with a vendor or separately with payments and contracts.
Determine if zip is associated with vendor, department or the contract.

Department_id is derived from associated vendor.

Payment records are considered duplicates for any of the following:
- voucher_number is the same.
- vendor_id, department_id, check_date, and contract_number are the same.

On duplicate contracts, prefer higher revision number.
Otherwise, if modified date is available prefer more recent record.
Otherwise, prefer first received.

# What tables are we expecting
+--------------------------------------------------------------------------------------+
| Vendor                                                                               |
+----------------+------------+----------------+---------------------------------------+
| Column         | Constraint | Type           | Note                                  |
+----------------+------------+----------------+---------------------------------------+
| VendorID       | (PK)       | VARCHAR(32)    | Fixed length?                         |
| vendorName     |            | VARCHAR(32)    |                                       |
+----------------+------------+----------------+---------------------------------------+

+--------------------------------------------------------------------------------------+
| Department                                                                           |
+----------------+------------+----------------+---------------------------------------+
| Column         | Constraint | Type           | Note                                  |
+----------------+------------+----------------+---------------------------------------+
| DepartmentID   | (PK)       | VARCHAR(32)    |                                       |
| VendorID       | (FK)       | VARCHAR(32)    |                                       |
| DepartmentName |            | VARCHAR(32)    |                                       |
| ZIP            | *          | VARCHAR(32)    | Fixed length?                         |
+----------------+------------+----------------+---------------------------------------+

+--------------------------------------------------------------------------------------+
| Contract                                                                             |
+----------------+------------+----------------+---------------------------------------+
| Column         | Constraint | Type           | Note                                  |
+----------------+------------+----------------+---------------------------------------+
| ContractID     | (PK)       | VARCHAR(32)    | From `purchase_order_contract_number` |
| ContractType   |            | VARCHAR(32)    |                                       |
| VendorID       | (FK)       | VARCHAR(32)    |                                       | 
| DepartmentID   | (FK)       | VARCHAR(32)    |                                       |
| AwardAmount    |            | DECIMAL(15, 2) |                                       |
| ApprovalDate   |            | DATE ONLY      |                                       |
| RevisionNumber |            | INTEGER        |                                       |
+----------------+------------+----------------+---------------------------------------+

+--------------------------------------------------------------------------------------+
| Payment                                                                              |
+----------------+------------+----------------+---------------------------------------+
| Column         | Constraint | Type           | Note                                  |
+----------------+------------+----------------+---------------------------------------+
| PaymentID      | (PK)       | VARCHAR(32)    | From `voucher_number`                 |
| ContractID     | (FK)       | VARCHAR(32)    | From `contract_number`                |
| Amount         |            | DECIMAL(15, 2) |                                       |
| CheckDate      |            | DATE ONLY      |                                       |
+----------------+------------+----------------+---------------------------------------+
