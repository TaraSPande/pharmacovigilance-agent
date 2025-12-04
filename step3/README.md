# ICH E2B(R3) XML Field Reference Guide
(credit: prompted and written by claude for xml formatting clarity and readability)

## Introduction
This guide explains all XML elements and their attributes in the ICH E2B(R3) adverse event reporting format. Each section describes the purpose, required/optional status, and possible values.

---

## Root Elements

### `<MCCI_IN200100UV01>`
**Purpose**: Root element for the entire batch transmission  
**Attributes**:
- `xmlns` (Required): Namespace URI = `"urn:hl7-org:v3"`
- `xsi:schemaLocation` (Required): Schema location URL
- `ITSVersion` (Required): Version = `"XML_1.0"`

### `<PORR_IN049016UV>`
**Purpose**: Individual message/case within a batch  
**Attributes**: None

---

## Core Structural Attributes

### `classCode`
**Purpose**: Defines the class/type of the element  
**Required**: Yes (on most elements)  
**Common Values**:
- `"INVSTG"` - Investigation (for investigationEvent, relatedInvestigation)
- `"SBADM"` - Substance Administration (for drug administration)
- `"OBS"` - Observation (for clinical observations, reactions, assessments)
- `"CACT"` - Control Act (for controlActProcess, controlActEvent)
- `"PSN"` - Person (for patient, reporter, sender person data)
- `"ORG"` - Organization (for companies, institutions)
- `"DEV"` - Device (for system identifiers)
- `"ASSIGNED"` - Assigned Entity (for roles and assignments)
- `"MMAT"` - Manufactured Material (for drugs, products)
- `"INST"` - Instance (for specific product instances)
- `"LOCE"` - Located Entity (for location references)
- `"TERR"` - Territory (for territorial authority)
- `"NAT"` - Nation (for country codes)
- `"COUNTRY"` - Country (for location specification)
- `"CATEGORY"` - Category (for organizers)
- `"ACT"` - Act (for actions taken)
- `"CNTRCT"` - Contract (for approvals/authorizations)
- `"QUAL"` - Qualified Entity (for qualifications)
- `"HLD"` - Holder (for authorization holders)
- `"MANU"` - Manufactured Product (for manufacturing info)
- `"ACTI"` - Active Ingredient (for drug ingredients)

### `moodCode`
**Purpose**: Indicates whether the element represents an event, intent, or other mood  
**Required**: Yes (on most clinical elements)  
**Common Values**:
- `"EVN"` - Event (actual occurrence) - **Most common**
- `"INT"` - Intent
- `"PRMS"` - Promise
- `"RQO"` - Request

### `determinerCode`
**Purpose**: Specifies whether element refers to a kind/class or specific instance  
**Required**: Yes (on entities)  
**Values**:
- `"INSTANCE"` - Specific instance (e.g., this particular patient)
- `"KIND"` - Kind/type (e.g., this type of drug)

### `typeCode`
**Purpose**: Specifies the relationship type between connected elements  
**Required**: Yes (on relationship elements)  
**Common Values**:
- `"SUBJ"` - Subject (the subject of an observation/investigation)
- `"COMP"` - Component (part of a larger structure)
- `"SBJ"` - Subject (alternate form)
- `"CSM"` - Consumable (what was consumed/administered)
- `"PRF"` - Performer (who performed the action)
- `"AUT"` - Author (who authored/reported)
- `"RCV"` - Receiver (message recipient)
- `"SND"` - Sender (message sender)
- `"RSON"` - Reason (indication for action)
- `"CAUS"` - Cause (causal relationship)
- `"PERT"` - Pertains to (related information)
- `"SPRT"` - Support (supporting information)
- `"LOC"` - Location (where occurred)
- `"HLD"` - Holder (who holds authorization)

---

## Identification Elements

### `<id>`
**Purpose**: Unique identifier  
**Attributes**:
- `extension` (Required): The actual ID value (e.g., case number, message ID)
- `root` (Required): OID that identifies the namespace/authority
  - `"2.16.840.1.113883.3.989.2.1.3.1"` - Message identifier
  - `"2.16.840.1.113883.3.989.2.1.3.2"` - Worldwide unique case ID
  - `"2.16.840.1.113883.3.989.2.1.3.22"` - Batch number
  - `"2.16.840.1.113883.3.989.2.1.3.11"` - Message sender
  - `"2.16.840.1.113883.3.989.2.1.3.12"` - Message receiver
  - `"2.16.840.1.113883.3.989.2.1.3.4"` - Authorization/NDA number
- `nullFlavor` (Optional): Used when ID not available
  - `"NI"` - No Information
  - `"UNK"` - Unknown
  - `"ASKU"` - Asked but unknown

---

## Time Elements

### `<creationTime>`
**Purpose**: When the message/report was created  
**Attributes**:
- `value` (Required): Date-time in format `YYYYMMDDHHmmss-ZZZZ`
  - Example: `"20220614101010-0500"` (June 14, 2022, 10:10:10 AM EST)

### `<effectiveTime>`
**Purpose**: Time period when something occurred  
**Attributes**:
- `value` (Optional): Single point in time
- `xsi:type` (Optional): Type specification
  - `"IVL_TS"` - Interval of time (with `<low>` and/or `<high>` child elements)
- `nullFlavor` (Optional): When time is unknown (`"NI"`, `"UNK"`, `"ASKU"`)

**Child Elements**:
- `<low value="...">` - Start date/time
- `<high value="...">` - End date/time

### `<availabilityTime>`
**Purpose**: When information became available  
**Attributes**:
- `value` (Required): Date-time in format `YYYYMMDDHHmmss-ZZZZ`

### `<birthTime>`
**Purpose**: Patient's date of birth  
**Attributes**:
- `value` (Required): Date in format `YYYYMMDD`
  - Example: `"20010615"` (June 15, 2001)

---

## Code Elements

### `<code>`
**Purpose**: Coded value from a terminology system  
**Attributes**:
- `code` (Required): The actual code value
- `codeSystem` (Required): OID of the coding system
  - `"2.16.840.1.113883.3.989.2.1.1.19"` - ICH E2B element codes
  - `"2.16.840.1.113883.6.163"` - MedDRA codes
  - `"2.16.840.1.113883.6.69"` - NDC (drug codes)
  - `"1.0.3166.1.2.2"` - ISO country codes
  - `"1.0.5218"` - HL7 Administrative Gender
  - `"2.16.840.1.113883.3.26.1.1"` - NCI Thesaurus
  - `"0.4.0.127.0.16.1.1.2.6"` - EDQM route of administration
  - `"0.4.0.127.0.16.1.1.2.1"` - EDQM pharmaceutical dose form
- `codeSystemVersion` (Optional): Version of the code system
- `displayName` (Optional): Human-readable name
- `nullFlavor` (Optional): When code is not available

**Common Code Values by System**:

#### ICH E2B Element Codes (2.16.840.1.113883.3.989.2.1.1.19)
- `"1"` - additionalDocumentsAvailable
- `"3"` - age
- `"4"` - Age Group
- `"10"` - comment
- `"12"` - congenitalAnomalyBirthDefect
- `"18"` - historyAndConcurrentConditionText
- `"19"` - indication
- `"20"` - interventionCharacterization
- `"21"` - isLifeThreatening
- `"23"` - localCriteriaForExpedited
- `"26"` - otherMedicallyImportantCondition
- `"27"` - outcome
- `"29"` - reaction
- `"30"` - reactionForTranslation
- `"33"` - requiresInpatientHospitalization
- `"34"` - resultsInDeath
- `"35"` - resultsInPersistentOrSignificantDisability
- `"37"` - termHighlightedByReporter
- `"39"` - causality

#### Administrative Gender (1.0.5218)
- `"0"` - Unknown
- `"1"` - Male
- `"2"` - Female
- `"9"` - Not applicable

#### Age Group (2.16.840.1.113883.3.989.2.1.1.9)
- `"1"` - Neonate
- `"2"` - Infant
- `"3"` - Child
- `"4"` - Adolescent
- `"5"` - Adult
- `"6"` - Elderly

#### Drug Characterization (2.16.840.1.113883.3.989.2.1.1.13)
- `"1"` - Suspect
- `"2"` - Concomitant
- `"3"` - Interacting

#### Outcome Codes (2.16.840.1.113883.3.989.2.1.1.11)
- `"1"` - Recovered/resolved
- `"2"` - Recovering/resolving
- `"3"` - Not recovered/not resolved/ongoing
- `"4"` - Recovered/resolved with sequelae
- `"5"` - Fatal
- `"6"` - Unknown

#### Report Type (2.16.840.1.113883.3.989.2.1.1.2)
- `"1"` - Spontaneous report
- `"2"` - Report from study
- `"3"` - Other
- `"4"` - Not available to sender

#### Sender Type (2.16.840.1.113883.3.989.2.1.1.7)
- `"1"` - Pharmaceutical company
- `"2"` - Regulatory authority
- `"3"` - Health professional
- `"4"` - Regional pharmacovigilance center
- `"5"` - WHO collaborating center

#### Reporter Qualification (2.16.840.1.113883.3.989.2.1.1.6)
- `"1"` - Physician
- `"2"` - Pharmacist
- `"3"` - Other health professional
- `"4"` - Lawyer
- `"5"` - Consumer or other non-health professional

#### Action Taken (2.16.840.1.113883.3.989.2.1.1.15)
- `"0"` - Unknown
- `"1"` - Drug withdrawn
- `"2"` - Dose reduced
- `"3"` - Dose increased
- `"4"` - Dose not changed
- `"5"` - Not applicable

---

## Value Elements

### `<value>`
**Purpose**: The actual value of an observation or data element  
**Attributes**:
- `xsi:type` (Required): Data type
  - `"BL"` - Boolean (true/false)
  - `"CE"` - Coded element (with code system)
  - `"ST"` - String/text
  - `"ED"` - Encapsulated data (text content)
  - `"PQ"` - Physical quantity (with unit)
  - `"INT"` - Integer
- `value` (Conditional): The actual value (required for BL, PQ, INT)
  - For BL: `"true"` or `"false"`
  - For PQ: numeric value
- `code` (Conditional): Code value (required for CE type)
- `codeSystem` (Conditional): Code system OID (required for CE type)
- `displayName` (Optional): Human-readable name (for CE type)
- `unit` (Conditional): Unit of measure (required for PQ type)
  - `"a"` - Years (annum)
  - `"mo"` - Months
  - `"wk"` - Weeks
  - `"d"` - Days
  - `"h"` - Hours
  - `"kg"` - Kilograms
  - `"mg"` - Milligrams
- `nullFlavor` (Optional): When value is not available
  - `"NI"` - No Information
  - `"UNK"` - Unknown
  - `"ASKU"` - Asked but unknown
  - `"NAV"` - Not available
  - `"MSK"` - Masked

**Examples**:
```xml
<!-- Boolean -->
<value xsi:type="BL" value="true"/>

<!-- Boolean with null flavor -->
<value xsi:type="BL" nullFlavor="NI"/>

<!-- Coded value -->
<value xsi:type="CE" code="1" displayName="Physician" codeSystem="2.16.840.1.113883.3.989.2.1.1.6"/>

<!-- String -->
<value xsi:type="ST">Not Suspected</value>

<!-- Encapsulated data (text) -->
<value xsi:type="ED">Patient experienced severe headache</value>

<!-- Physical quantity -->
<value xsi:type="PQ" value="48" unit="a"/>
```

---

## Product/Drug Elements

### `<kindOfProduct>`
**Purpose**: Represents a type/kind of product (drug)  
**Attributes**:
- `classCode` (Required): `"MMAT"` - Manufactured Material
- `determinerCode` (Required): `"KIND"` - Indicates this is a kind/type, not specific instance

### `<instanceOfKind>`
**Purpose**: Represents a specific instance of a product type  
**Attributes**:
- `classCode` (Required): `"INST"` - Instance

### `<productInstanceInstance>`
**Purpose**: Specific product instance with lot/batch information  
**Attributes**:
- `determinerCode` (Required): `"INSTANCE"`
- `classCode` (Required): `"MMAT"` - Manufactured Material

### `<substanceAdministration>`
**Purpose**: Drug administration event  
**Attributes**:
- `classCode` (Required): `"SBADM"` - Substance Administration
- `moodCode` (Required): `"EVN"` - Event (actual administration)

### `<consumable>`
**Purpose**: What was consumed/administered  
**Attributes**:
- `typeCode` (Required): `"CSM"` - Consumable

### `<ingredient>`
**Purpose**: Active ingredient in a drug  
**Attributes**:
- `classCode` (Required): `"ACTI"` - Active ingredient

### `<ingredientSubstance>`
**Purpose**: The actual substance that is the ingredient  
**Attributes**:
- `classCode` (Required): `"MMAT"` - Manufactured Material
- `determinerCode` (Required): `"KIND"`

### `<asManufacturedProduct>`
**Purpose**: Manufacturing/authorization information  
**Attributes**:
- `classCode` (Required): `"MANU"` - Manufactured

### `<approval>`
**Purpose**: Drug authorization/approval information  
**Attributes**:
- `classCode` (Required): `"CNTRCT"` - Contract
- `moodCode` (Required): `"EVN"` - Event

### `<formCode>`
**Purpose**: Pharmaceutical dose form (tablet, capsule, etc.)  
**Attributes**:
- `code` (Optional): Form code from terminology
- `codeSystem` (Required): `"0.4.0.127.0.16.1.1.2.1"` - EDQM dose form codes
- `displayName` (Optional): Human-readable form name

### `<routeCode>`
**Purpose**: Route of administration  
**Attributes**:
- `code` (Required): Route code
  - `"001"` - Oral
  - `"002"` - Intravenous
  - `"003"` - Intramuscular
  - `"004"` - Subcutaneous
  - etc.
- `codeSystem` (Required): `"0.4.0.127.0.16.1.1.2.6"` - EDQM route codes
- `displayName` (Optional): Human-readable route name

**Child Element**:
- `<originalText>` - Free text description of route

### `<lotNumberText>`
**Purpose**: Batch/lot number of the drug  
**Content**: Text value (e.g., `"LOT12345"` or `"UNKNOWN"`)

---

## Patient/Person Elements

### `<player1>` (Patient)
**Purpose**: The patient entity  
**Attributes**:
- `classCode` (Required): `"PSN"` - Person
- `determinerCode` (Required): `"INSTANCE"`

### `<name>`
**Purpose**: Person's name  
**Content**: Text (initials for patient) or child elements for full name  
**Child Elements**:
- `<prefix>` - Title (Dr., Mr., Mrs., etc.)
- `<given>` - Given/first name
- `<family>` - Family/last name

### `<administrativeGenderCode>`
**Purpose**: Patient's gender  
**Attributes**:
- `code` (Required): Gender code (see above)
- `displayName` (Optional): Gender name
- `codeSystem` (Required): `"1.0.5218"`

### `<primaryRole>`
**Purpose**: Patient's role in investigation  
**Attributes**:
- `classCode` (Required): `"INVSBJ"` - Investigation Subject

### `<assignedPerson>`
**Purpose**: A person in an assigned role (reporter, sender)  
**Attributes**:
- `classCode` (Required): `"PSN"` - Person
- `determinerCode` (Required): `"INSTANCE"`

### `<asQualifiedEntity>`
**Purpose**: Qualification information for a person  
**Attributes**:
- `classCode` (Required): `"QUAL"` - Qualified Entity

### `<asLocatedEntity>`
**Purpose**: Location/country information for a person  
**Attributes**:
- `classCode` (Required): `"LOCE"` - Located Entity

---

## Organization Elements

### `<representedOrganization>`
**Purpose**: An organization (company, institution)  
**Attributes**:
- `classCode` (Required): `"ORG"` - Organization
- `determinerCode` (Required): `"INSTANCE"`

### `<playingOrganization>`
**Purpose**: Organization in a role  
**Attributes**:
- `classCode` (Required): `"ORG"` - Organization
- `determinerCode` (Required): `"INSTANCE"`

### `<holder>`
**Purpose**: Organization that holds authorization  
**Attributes**:
- `typeCode` (Required): `"HLD"` - Holder

---

## Clinical Observation Elements

### `<observation>`
**Purpose**: A clinical observation (reaction, age, etc.)  
**Attributes**:
- `classCode` (Required): `"OBS"` - Observation
- `moodCode` (Required): `"EVN"` - Event

### `<observationEvent>`
**Purpose**: An observation event (comments, metadata)  
**Attributes**:
- `classCode` (Required): `"OBS"` - Observation
- `moodCode` (Required): `"EVN"` - Event

### `<adverseEventAssessment>`
**Purpose**: Assessment of adverse event  
**Attributes**:
- `classCode` (Required): `"INVSTG"` - Investigation
- `moodCode` (Required): `"EVN"` - Event

### `<causalityAssessment>`
**Purpose**: Assessment of causal relationship  
**Attributes**:
- `classCode` (Required): `"OBS"` - Observation
- `moodCode` (Required): `"EVN"` - Event

### `<adverseEffectReference>`
**Purpose**: Reference to a specific adverse effect/reaction  
**Attributes**:
- `classCode` (Required): `"OBS"` - Observation
- `moodCode` (Required): `"EVN"` - Event

### `<productUseReference>`
**Purpose**: Reference to a specific drug use  
**Attributes**:
- `classCode` (Required): `"SBADM"` - Substance Administration
- `moodCode` (Required): `"EVN"` - Event

---

## Relationship Elements

### `<subject>`, `<subject1>`, `<subject2>`
**Purpose**: Indicates subject of an observation/investigation  
**Attributes**:
- `typeCode` (Required): `"SUBJ"` or `"SBJ"` - Subject

### `<component>`, `<component1>`
**Purpose**: Component/part of a larger structure  
**Attributes**:
- `typeCode` (Required): `"COMP"` - Component

### `<subjectOf>`, `<subjectOf1>`, `<subjectOf2>`
**Purpose**: This entity is subject of something  
**Attributes**:
- `typeCode` (Required): `"SUBJ"` or `"SBJ"` - Subject

### `<inboundRelationship>`
**Purpose**: Relationship coming into this element  
**Attributes**:
- `typeCode` (Required): Relationship type
  - `"RSON"` - Reason (for indications)
  - `"CAUS"` - Cause (for actions taken)

### `<outboundRelationship>`, `<outboundRelationship2>`
**Purpose**: Relationship going out from this element  
**Attributes**:
- `typeCode` (Required): Relationship type
  - `"COMP"` - Component
  - `"PERT"` - Pertains to
  - `"SPRT"` - Support

### `<author>`
**Purpose**: Who authored/created this information  
**Attributes**:
- `typeCode` (Required): `"AUT"` - Author

### `<performer>`
**Purpose**: Who performed an action  
**Attributes**:
- `typeCode` (Required): `"PRF"` - Performer

---

## Organizer Elements

### `<organizer>`
**Purpose**: Groups related information together  
**Attributes**:
- `classCode` (Required): `"CATEGORY"` - Category
- `moodCode` (Required): `"EVN"` - Event

**Common Organizer Codes** (codeSystem 2.16.840.1.113883.3.989.2.1.1.20):
- `"1"` - relevantMedicalHistoryAndConcurrentConditions
- `"2"` - drugHistory
- `"4"` - drugInformation

---

## Address and Contact Elements

### `<addr>`
**Purpose**: Physical address  
**Child Elements**:
- `<streetAddressLine>` - Street address
- `<city>` - City
- `<state>` - State/province
- `<postalCode>` - ZIP/postal code
- `<country>` - Country code

### `<telecom>`
**Purpose**: Telecommunication address  
**Attributes**:
- `value` (Required): Contact value with prefix
  - `"tel:1234567890"` - Phone number
  - `"fax:1234567890"` - Fax number
  - `"mailto:email@example.com"` - Email address

---

## Location Elements

### `<location>`
**Purpose**: Geographic location  
**Attributes**:
- `typeCode` (Required): `"LOC"` - Location
- `classCode` (Optional): Type of location
  - `"COUNTRY"` - Country
  - `"NAT"` - Nation

### `<locatedEntity>`
**Purpose**: Entity that is located somewhere  
**Attributes**:
- `classCode` (Required): `"LOCE"` - Located Entity

### `<locatedPlace>`
**Purpose**: The place where something is located  
**Attributes**:
- `determinerCode` (Required): `"INSTANCE"`
- `classCode` (Required): `"COUNTRY"` or `"NAT"`

### `<territory>`
**Purpose**: Territorial jurisdiction  
**Attributes**:
- `classCode` (Required): `"NAT"` - Nation
- `determinerCode` (Required): `"INSTANCE"`

### `<territorialAuthority>`
**Purpose**: Authority governing a territory  
**Attributes**:
- `classCode` (Required): `"TERR"` - Territory

---

## Investigation Elements

### `<investigationEvent>`
**Purpose**: The main investigation/case  
**Attributes**:
- `classCode` (Required): `"INVSTG"` - Investigation
- `moodCode` (Required): `"EVN"` - Event

### `<relatedInvestigation>`
**Purpose**: Related investigation/report  
**Attributes**:
- `classCode` (Required): `"INVSTG"` - Investigation
- `moodCode` (Required): `"EVN"` - Event

**Common Related Investigation Codes** (codeSystem 2.16.840.1.113883.3.989.2.1.1.22):
- `"1"` - initialReport
- `"2"` - sourceReport

### `<investigationCharacteristic>`
**Purpose**: Characteristic/metadata about investigation  
**Attributes**:
- `classCode` (Required): `"OBS"` - Observation
- `moodCode` (Required): `"EVN"` - Event

**Common Characteristic Codes** (codeSystem 2.16.840.1.113883.3.989.2.1.1.23):
- `"1"` - ICH ReportType
- `"2"` - otherCaseIds

---

## Control Elements

### `<controlActProcess>`
**Purpose**: Control wrapper for message processing  
**Attributes**:
- `classCode` (Required): `"CACT"` - Control Act
- `moodCode` (Required): `"EVN"` - Event

### `<controlActEvent>`
**Purpose**: Control event within processing  
**Attributes**:
- `classCode` (Required): `"CACT"` - Control Act
- `moodCode` (Required): `"EVN"` - Event

---

## Role Elements

### `<assignedEntity>`
**Purpose**: Entity in an assigned role  
**Attributes**:
- `classCode` (Required): `"ASSIGNED"` - Assigned

### `<role>`
**Purpose**: A role (generic)  
**Attributes**:
- `classCode` (Required): Role type (e.g., `"HLD"` for Holder)

---

## Device Elements

### `<device>`
**Purpose**: System/device identifier  
**Attributes**:
- `classCode` (Required): `"DEV"` - Device
- `determinerCode` (Required): `"INSTANCE"`

### `<receiver>`
**Purpose**: Message receiver  
**Attributes**:
- `typeCode` (Required): `"RCV"` - Receiver

### `<sender>`
**Purpose**: Message sender  
**Attributes**:
- `typeCode` (Required): `"SND"` - Sender

---

## Interaction Elements

### `<interactionId>`
**Purpose**: Identifies the type of HL7 interaction  
**Attributes**:
- `extension` (Required): Interaction name
  - `"MCCI_IN200100UV01"` - Batch transmission
  - `"PORR_IN049016UV"` - Individual case report
- `root` (Required): `"2.16.840.1.113883.1.6"` - HL7 interaction ID root

### `<processingCode>`
**Purpose**: Processing mode  
**Attributes**:
- `code` (Required): Processing code
  - `"P"` - Production
  - `"T"` - Training/test
  - `"D"` - Debugging

### `<processingModeCode>`
**Purpose**: Processing mode detail  
**Attributes**:
- `code` (Required): Mode code
  - `"I"` - Immediate
  - `"A"` - Archive
  - `"R"` - Restore from archive
  - `"T"` - Current processing

### `<acceptAckCode>`
**Purpose**: Acknowledgment handling  
**Attributes**:
- `code` (Required): Acknowledgment code
  - `"AL"` - Always send acknowledgment
  - `"NE"` - Never send acknowledgment
  - `"ER"` - Send acknowledgment on error only
  - `"SU"` - Send acknowledgment on success only

### `<responseModeCode>`
**Purpose**: Response mode  
**Attributes**:
- `code` (Required): Response mode
  - `"D"` - Deferred (batch)
  - `"I"` - Immediate

---

## Priority Elements

### `<priorityNumber>`
**Purpose**: Priority ranking (e.g., for primary sources)  
**Attributes**:
- `value` (Required): Numeric priority (e.g., `"1"` for primary source)

---

## Method Elements

### `<methodCode>`
**Purpose**: Method used for assessment  
**Child Element**:
- `<originalText>` - Free text method description (e.g., "Global Introspection", "WHO-UMC")

---

## Status Elements

### `<statusCode>`
**Purpose**: Status of investigation/case  
**Attributes**:
- `code` (Required): Status code
  - `"active"` - Active/ongoing
  - `"completed"` - Completed
  - `"aborted"` - Aborted
  - `"suspended"` - Suspended

---

## Text Elements

### `<text>`
**Purpose**: Narrative text content  
**Content**: Free text (e.g., case narrative)

### `<originalText>`
**Purpose**: Original text as reported  
**Content**: Free text

---

## Required vs Optional Fields Summary

### Always Required
- `classCode` on most elements
- `moodCode` on clinical/observation elements
- `determinerCode` on entity elements
- `typeCode` on relationship elements
- `root` on `<id>` elements
- `extension` on `<id>` elements (unless nullFlavor used)
- `value` on `<creationTime>`, `<effectiveTime>`, etc.
- `xsi:type` on `<value>` elements

### Commonly Optional
- `displayName` on code elements (but recommended for readability)
- `codeSystemVersion` (but recommended)
- `nullFlavor` (only when value is unavailable)
- Address components (city, state, etc.)
- Contact information (phone, email)

### Conditional (Required in Context)
- `code` and `codeSystem` on `<value>` when type is CE
- `unit` on `<value>` when type is PQ
- Authorization information if drug is approved
- Seriousness criteria for reactions
- Reporter qualification for primary sources

---

## Common nullFlavor Values

When data is not available, use `nullFlavor` attribute instead of providing a value:
- `"NI"` - No Information (not available, not provided)
- `"UNK"` - Unknown (value exists but is not known)
- `"ASKU"` - Asked but unknown (specifically asked but answer was not known)
- `"NAV"` - Not available (temporarily unavailable)
- `"MSK"` - Masked (value exists but is hidden for privacy/security)
- `"NA"` - Not applicable (the concept doesn't apply in this context)
- `"NASK"` - Not asked (question was not asked)
- `"OTH"` - Other (value exists but is not in the value set)

**Usage Example**:
```xml
<!-- When seriousness criterion is not known -->
<value xsi:type="BL" nullFlavor="NI"/>

<!-- When effective time is asked but unknown -->
<effectiveTime nullFlavor="ASKU"/>
```

---

## Race Codes (NCI Thesaurus - 2.16.840.1.113883.3.26.1.1)

Common race codes for `<observation>` with code="C17049":
- `"C41259"` - American Indian or Alaska Native
- `"C41260"` - Asian
- `"C16352"` - Black or African American
- `"C41219"` - Native Hawaiian or Other Pacific Islander
- `"C41261"` - White
- `"C17998"` - Unknown
- `"C43234"` - Declined to answer

---

## Ethnicity Codes (NCI Thesaurus - 2.16.840.1.113883.3.26.1.1)

Common ethnicity codes for `<observation>` with code="C16564":
- `"C17459"` - Hispanic or Latino
- `"C41222"` - Not Hispanic or Latino
- `"C17998"` - Unknown
- `"C43234"` - Declined to answer

---

## MedDRA Concepts

### What is MedDRA?
Medical Dictionary for Regulatory Activities - the standard medical terminology for adverse events

### Where Used
- Reaction/adverse event coding (`<value>` in reaction `<observation>`)
- Indication coding (what the drug was prescribed for)

### Attributes
- `codeSystem`: `"2.16.840.1.113883.6.163"`
- `codeSystemVersion`: Version number (e.g., `"25.0"`, `"26.1"`)
- `code`: MedDRA LLT or PT code (8-digit number)
  - Example: `"10027940"` - Deep vein thrombosis
  - Example: `"10009896"` - Colitis ischaemic

### Structure
```xml
<value xsi:type="CE" 
       code="10027940" 
       codeSystem="2.16.840.1.113883.6.163" 
       codeSystemVersion="25.0"/>
```

---

## NDC (National Drug Code) System

### What is NDC?
National Drug Code - FDA's identifier for drugs marketed in the US

### Where Used
- Drug product identification in `<code>` element within `<kindOfProduct>`

### Attributes
- `codeSystem`: `"2.16.840.1.113883.6.69"`
- `codeSystemVersion`: Date stamp (e.g., `"201411011202"`)
- `code`: NDC code in format XXXXX-XXXX-XX or variations

### Structure
```xml
<code code="59762-2858" 
      codeSystem="2.16.840.1.113883.6.69" 
      codeSystemVersion="201411011202"/>
```

---

## ISO Country Codes

### What is ISO 3166?
International standard for country codes

### Where Used
- Patient country
- Reporter country
- Sender country
- Country where reaction occurred
- Country of drug authorization

### Attributes
- `codeSystem`: `"1.0.3166.1.2.2"` (ISO 3166-1 alpha-2)
- `code`: Two-letter country code

### Common Codes
- `"US"` - United States
- `"GB"` - United Kingdom
- `"CA"` - Canada
- `"DE"` - Germany
- `"FR"` - France
- `"JP"` - Japan
- `"CN"` - China
- `"AU"` - Australia
- `"BR"` - Brazil
- `"IN"` - India
- `"MX"` - Mexico

### Structure
```xml
<code code="US" codeSystem="1.0.3166.1.2.2"/>
```

---

## EDQM Standard Terms

### Route of Administration (0.4.0.127.0.16.1.1.2.6)

Common routes:
- `"001"` - Oral
- `"002"` - Intravenous (IV)
- `"003"` - Intramuscular (IM)
- `"004"` - Subcutaneous
- `"005"` - Topical
- `"006"` - Inhalation
- `"007"` - Rectal
- `"008"` - Ophthalmic
- `"009"` - Otic (ear)
- `"010"` - Nasal
- `"011"` - Transdermal
- `"012"` - Vaginal
- `"013"` - Sublingual
- `"014"` - Buccal
- `"015"` - Intrathecal

### Pharmaceutical Dose Form (0.4.0.127.0.16.1.1.2.1)

Common forms (code system, specific codes vary):
- Tablet
- Capsule
- Solution
- Suspension
- Injection
- Cream
- Ointment
- Gel
- Patch
- Spray
- Drops
- Powder

---

## Term Highlighted by Reporter

### Purpose
Indicates whether the reporter explicitly highlighted/emphasized this term

### Code System
`"2.16.840.1.113883.3.989.2.1.1.10"`

### Values
- `"1"` - Reporter highlighted this term
- `"2"` - Reporter did not highlight this term
- `"3"` - Not applicable/unknown

### Structure
```xml
<observation classCode="OBS" moodCode="EVN">
  <code code="37" 
        codeSystem="2.16.840.1.113883.3.989.2.1.1.19" 
        displayName="termHighlightedByReporter"/>
  <value code="3" 
         codeSystem="2.16.840.1.113883.3.989.2.1.1.10" 
         xsi:type="CE"/>
</observation>
```

---

## First Sender Type

### Code System
`"2.16.840.1.113883.3.989.2.1.1.3"`

### Values
- `"1"` - Regulator (regulatory authority was first sender)
- `"2"` - Other (non-regulator was first sender)

### Where Used
In `<relatedInvestigation>` for initial report

---

## Author/Reporter Codes

### Code System
`"2.16.840.1.113883.3.989.2.1.1.21"`

### Values
- `"1"` - Sender (pharmaceutical company submitting report)
- `"2"` - Literature
- `"3"` - sourceReporter (primary source who observed event)

### Where Used
In `<performer>` and `<author>` elements to identify who provided information

---

## FDA-Specific Elements

### Local Criteria Report Type
**Code**: `"C54588"` (codeSystem: `"2.16.840.1.113883.3.26.1.1"`)

**Values** (codeSystem: `"2.16.840.1.113883.3.989.5.1.2.2.1.1.1"`):
- `"1"` - 15-Day (expedited report)
- `"2"` - Periodic (periodic safety report)

### Combination Product Report Indicator
**Code**: `"C156384"` (codeSystem: `"2.16.840.1.113883.3.26.1.1"`)

**Value**: Boolean (true if product is a combination product)

### Required Intervention
**Code**: `"7"` (codeSystem: `"2.16.840.1.113883.3.989.5.1.2.2.1.3"`)

**Value**: Boolean indicating if intervention was required to prevent permanent damage

---

## Organizer Categories

### Code System
`"2.16.840.1.113883.3.989.2.1.1.20"`

### Categories
- `"1"` - relevantMedicalHistoryAndConcurrentConditions
  - Contains: Medical history text, concurrent conditions
  - Component code `"18"` - historyAndConcurrentConditionText

- `"2"` - drugHistory
  - Contains: Past drug use history (not related to this event)
  - Components: `<substanceAdministration>` elements

- `"4"` - drugInformation
  - Contains: All drugs involved in this case
  - Components: `<substanceAdministration>` elements for each drug

---

## Data Type Patterns

### Boolean Pattern
```xml
<value xsi:type="BL" value="true"/>
<value xsi:type="BL" value="false"/>
<value xsi:type="BL" nullFlavor="NI"/>
```

### Coded Element Pattern
```xml
<value xsi:type="CE" 
       code="1" 
       displayName="Suspect" 
       codeSystem="2.16.840.1.113883.3.989.2.1.1.13"/>
```

### String Pattern
```xml
<value xsi:type="ST">Free text goes here</value>
```

### Physical Quantity Pattern
```xml
<value xsi:type="PQ" value="48" unit="a"/>
```

### Encapsulated Data Pattern
```xml
<value xsi:type="ED">Narrative text content</value>
```

---

## Element Hierarchy Rules

### Investigation Structure
```
investigationEvent (the case)
  └── component
      └── adverseEventAssessment (clinical assessment)
          └── subject1
              └── primaryRole (patient)
                  └── player1 (patient demographics)
                  └── subjectOf2 (patient observations)
                      └── observation (reactions, age, etc.)
                      └── organizer (drug info, medical history)
          └── component (drug characterizations)
              └── causalityAssessment
```

### Drug Structure
```
organizer (drugInformation)
  └── component
      └── substanceAdministration (each drug)
          └── id (unique drug ID)
          └── consumable
              └── instanceOfKind
                  └── kindOfProduct (drug details)
                      └── code (NDC)
                      └── name
                      └── asManufacturedProduct (authorization)
                      └── ingredient (active ingredients)
          └── outboundRelationship2 (dosage details)
          └── inboundRelationship (indication, action taken)
```

### Reaction Structure
```
subjectOf2
  └── observation (reaction)
      └── id (unique reaction ID)
      └── code (code="29" = reaction)
      └── effectiveTime (when it started)
      └── value (MedDRA code)
      └── location (country)
      └── outboundRelationship2 (additional details)
          └── observation (translation, highlighted, seriousness, outcome)
```

---

## Causality Assessment Structure

Links a specific drug to a specific reaction with assessment details:

```xml
<component typeCode="COMP">
  <causalityAssessment classCode="OBS" moodCode="EVN">
    <code code="39" displayName="causality"/>
    <value xsi:type="ST">Suspected</value>
    <methodCode>
      <originalText>Global Introspection</originalText>
    </methodCode>
    <author typeCode="AUT">
      <assignedEntity classCode="ASSIGNED">
        <code>
          <originalText>PHARMACEUTICAL COMPANY</originalText>
        </code>
      </assignedEntity>
    </author>
    <subject1 typeCode="SUBJ">
      <adverseEffectReference classCode="OBS" moodCode="EVN">
        <id root="[reaction-id]"/>
      </adverseEffectReference>
    </subject1>
    <subject2 typeCode="SUBJ">
      <productUseReference classCode="SBADM" moodCode="EVN">
        <id root="[drug-id]"/>
      </productUseReference>
    </subject2>
  </causalityAssessment>
</component>
```

**Key Points**:
- Links via `<id>` references (must match exact IDs from drug and reaction)
- `subject1` = the reaction
- `subject2` = the drug
- Multiple assessments can exist for different drug-reaction pairs
- Different assessors (company vs. reporter) can have different conclusions

---

## ID Cross-Referencing

### Critical ID Types
1. **Drug IDs**: Used in `<substanceAdministration>` within drug organizer
2. **Reaction IDs**: Used in reaction `<observation>` elements
3. **Case IDs**: 
   - Sender's case ID (extension in first `<id>`)
   - Worldwide unique ID (extension in second `<id>`)

### How References Work
```xml
<!-- Define drug with ID -->
<substanceAdministration>
  <id root="68d6f5ce-3b3b-45c7-92dd-69e06730c3a9"/>
  ...
</substanceAdministration>

<!-- Define reaction with ID -->
<observation>
  <id root="154eb889-958b-45f2-a02f-42d4d6f4657f"/>
  ...
</observation>

<!-- Reference them in causality assessment -->
<causalityAssessment>
  <subject1>
    <adverseEffectReference>
      <id root="154eb889-958b-45f2-a02f-42d4d6f4657f"/>
    </adverseEffectReference>
  </subject1>
  <subject2>
    <productUseReference>
      <id root="68d6f5ce-3b3b-45c7-92dd-69e06730c3a9"/>
    </productUseReference>
  </subject2>
</causalityAssessment>

<!-- Reference in drug characterization -->
<causalityAssessment>
  <code code="20" displayName="interventionCharacterization"/>
  <value code="1" displayName="Suspect"/>
  <subject2>
    <productUseReference>
      <id root="68d6f5ce-3b3b-45c7-92dd-69e06730c3a9"/>
    </productUseReference>
  </subject2>
</causalityAssessment>
```

---

## Best Practices

### 1. ID Generation
- Use UUIDs (RFC 4122) for unique IDs
- Keep IDs consistent across references
- Store mapping between internal IDs and XML IDs

### 2. Date Formats
- Full datetime: `YYYYMMDDHHmmss-ZZZZ` (e.g., `20220614101010-0500`)
- Date only: `YYYYMMDD` (e.g., `20010615`)
- Always include timezone offset for datetime

### 3. Code Systems
- Always provide `codeSystem` OID
- Include `codeSystemVersion` when available
- Use `displayName` for human readability

### 4. Null Flavors
- Use specific nullFlavor when data is unavailable
- Don't use nullFlavor AND provide a value
- Most common: `nullFlavor="NI"`

### 5. Required Minimums
Every case must have at minimum:
- Case identifiers (sender's ID and worldwide unique ID)
- Creation dates
- Patient initials
- At least one reaction
- At least one drug
- Sender information
- Report type

### 6. Multiple Reactions
- Each reaction gets its own `<observation>` with unique ID
- Each can have different start dates
- Each can have different seriousness criteria
- Link to drugs via causality assessments

### 7. Multiple Drugs
- Each drug gets its own `<substanceAdministration>` with unique ID
- Characterize each as Suspect, Concomitant, or Interacting
- Each can have different dosage information
- Link to reactions via causality assessments

---