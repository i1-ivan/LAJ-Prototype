Feature: Contract Notice Selection, Qualification and Non-Exclusion Criteria

  Background:
    Given a contracting authority is preparing a contract notice
    And no Virtual Company Dossier (VCD) concept currently exists in the system

  Scenario: VCD concept is not available
    Given the contracting authority is defining evidence requirements
    When the contracting authority looks for a VCD concept
    Then the system shall confirm that no VCD concept currently exists

  Scenario: Contract notice includes mandatory criteria
    Given a contracting authority is publishing a contract notice
    When the contract notice is published
    Then the contract notice shall include the selection criteria
    And the contract notice shall include the qualification criteria
    And the contract notice shall include the non-exclusion criteria

  Scenario: Contracting authority specifies documentation or criteria
    Given a contracting authority is publishing a contract notice
    When the contracting authority defines the requirements for economic operators
    Then the contracting authority shall specify either the documentation to be submitted by the economic operator
    Or the contracting authority shall specify the qualitative selection and exclusion criteria to be fulfilled by the economic operator

  Scenario: Criteria conform to Directive 2004/18/EC Article 45
    Given a contracting authority defines qualitative selection and exclusion criteria
    When the criteria are published in the contract notice
    Then the criteria shall be consistent with Directive 2004/18/EC Article 45 concerning the personal situation of the candidate or tenderer

  Scenario: Handling countries that do not issue certain documents or certificates
    Given an economic operator is located in a country that does not issue certain required documents or certificates
    When the economic operator attempts to submit evidence for a given criterion
    Then the contracting authority shall take into account that such documents or certificates may not be available in that country

  Scenario: Mapping of evidences to corresponding criteria
    Given a set of qualitative selection and exclusion criteria is defined in the contract notice
    When the individual evidences are identified for each criterion
    Then each evidence shall be precisely indicated and mapped to the corresponding criterion
    And this mapping shall support economic operators in fulfilling their submission activity
