# indicator-catalog Specification

## Purpose

Defines the pages of the Indicatori section that publish the text of Delibera ART 53/2024 on the indicators and penalties. Rapsodia's own indicators, with their definitions, data and contract values, are documented in the pages of each contract, not in this capability.

## Requirements

### Requirement: Regulatory background
The site SHALL publish the text of Delibera ART 53/2024, Allegato A, that defines each ART indicator and the full text of Measure 5 on penalties, citing measure and paragraph numbers.

#### Scenario: Reader looks for the source of an indicator
- **WHEN** a reader opens the entry of an indicator in the list of indicators of the Delibera
- **THEN** the entry cites the measure and the paragraph of the Delibera that define it, and shows the text of that paragraph

#### Scenario: Reader looks for the penalty rules
- **WHEN** a reader opens the page on penalties of the Delibera
- **THEN** it shows Measure 5 «Criteri di applicazione delle penali» with all its paragraphs, from 1 to 9, in the order of the Delibera

### Requirement: Generated Delibera pages
The pages on the Delibera SHALL be generated from a data bundle committed in the repository, and the committed pages SHALL match that bundle.

#### Scenario: Pages out of date
- **WHEN** a pull request changes the Delibera bundle without regenerating its pages, or changes a generated page without changing the bundle
- **THEN** the check on the pull request fails and names the Delibera folder

#### Scenario: Bundle changes
- **WHEN** the committed bundle changes and the pages are regenerated
- **THEN** the page diff corresponds to the bundle diff and nothing else

#### Scenario: Repeated generation
- **WHEN** the pages are generated twice from the same bundle
- **THEN** the two outputs are byte-identical

### Requirement: Literal text of the Delibera
The published text of the Delibera SHALL read as in the bundle, character for character: paragraph numbers, list letters and characters with a meaning in Markdown appear as written.

#### Scenario: Paragraph starting with a number
- **WHEN** a paragraph of the bundle starts with «14. La CMQ…» or «a) …»
- **THEN** the built page shows that number or letter as text at the start of the paragraph, not as an item of a numbered or lettered list

#### Scenario: Markdown characters in the text
- **WHEN** a paragraph contains `_`, `*`, `<` or `>`, as in «Dist_regolari» or «posti offerti*km»
- **THEN** the built page shows those characters, with no italic, bold or HTML effect

#### Scenario: Formula of an indicator
- **WHEN** a paragraph of the bundle contains a formula
- **THEN** the formula is rendered as typeset mathematics at its place in the paragraph, including formulas with accented letters such as `\mathit{Puntualità}`

### Requirement: Indicators as in the Delibera
The list of indicators SHALL contain the indicators of the bundle grouped by chapter, in the order of the Delibera, with the code only when the Delibera gives one.

#### Scenario: Indicator without a code
- **WHEN** a reader looks for Regolarità, Puntualità, Puntualità flex or Affidabilità
- **THEN** the indicator is listed with its full name and no code

#### Scenario: Chapter without indicators
- **WHEN** a chapter of the Delibera has no indicators, as Capo IX
- **THEN** the chapter is listed and says that it has no indicators

### Requirement: Stable indicator anchors
Each indicator SHALL have an anchor derived from its code, or from its name when it has no code, that stays the same in later versions of the bundle.

#### Scenario: Link to an indicator with a code
- **WHEN** a reader follows a link to `indicatori/delibera/indicatori/#pot`
- **THEN** they land on the entry of the POT indicator

#### Scenario: Link to an indicator without a code
- **WHEN** a reader follows a link to `indicatori/delibera/indicatori/#puntualita-flex`
- **THEN** they land on the entry of Puntualità flex

#### Scenario: Link to a paragraph or a formula
- **WHEN** a reader follows a link to a paragraph or formula anchor of the bundle, for example `#misura-5-punto-3` on the penalties page
- **THEN** they land on that paragraph or formula

### Requirement: Identified source
The index of the Delibera pages SHALL identify the source document by title, version, file name, SHA-256 checksum and a link to the document published by ART.

#### Scenario: Reader checks the source
- **WHEN** a reader opens the index of the Delibera pages
- **THEN** they see the title «Delibera ART n. 53/2024 – Allegato A», the version 2024-04-18, the PDF file name and checksum, and a link to the PDF on the ART website
