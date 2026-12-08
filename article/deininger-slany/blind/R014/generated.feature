Feature: Peppol Contract Notice Publication Compliance

  Scenario: Contract Notice Includes Mandatory Criteria
    Given a contracting authority is publishing a contract notice
    When the notice is prepared for publication
    Then it must include selection criteria
    And it must include qualification criteria
    And it must include non-exclusion criteria

  Scenario: Specification of Documentation Requirements
    Given a contracting authority is publishing a contract notice
    When defining requirements for economic operators
    Then they must either specify required documentation
    Or they must specify qualitative selection criteria
    Or they must specify exclusion criteria

  Scenario: Compliance with Directive 2004/18/EC Article 45
    Given a contracting authority is defining selection criteria
    When the criteria are established
    Then they must be consistent with Directive 2004/18/EC Article 45 regarding personal situation of candidates

  Scenario: Handling of Non-Issuing Countries
    Given a contracting authority is requiring documentation
    When certain countries do not issue such documents
    Then the notice must account for this exception

  Scenario: Evidence to Criteria Mapping
    Given a contracting authority has defined selection criteria
    When individual pieces of evidence are specified
    Then there must be a precise mapping between each evidence and the criteria it validates
    And this mapping must be clearly indicated in the notice to support economic operators
