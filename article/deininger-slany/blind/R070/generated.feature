Feature: Contract Notice Publication

  Scenario: Contracting authority publishes a contract notice
    Given a contracting authority is ready to publish a contract notice
    When the contracting authority publishes the contract notice
    Then the contract notice must include the selection criteria
    And the contract notice must include the qualification criteria
    And the contract notice must include the non-exclusion criteria

  Scenario: Documentation requirements for economic operators
    Given a contracting authority has published a contract notice
    When the contracting authority specifies documentation requirements
    Then the documentation that must be submitted by economic operators must be clearly defined
    And the criteria for qualitative selection and exclusion must be clearly defined

  Scenario: Compliance with directive 2004/18/EC
    Given the contracting authority has specified criteria
    When the criteria are reviewed
    Then the criteria must be consistent with directive 2004/18/EC
    And the criteria must include considerations from Article 45 regarding the personal situation of the candidate or tenderer

  Scenario: Consideration of document availability by country
    Given the contracting authority is aware of document availability issues
    When the criteria are defined
    Then the contracting authority must take into account that some countries do not issue certain documents or certificates

  Scenario: Mapping of evidences to criteria
    Given the contracting authority has defined criteria
    When the individual evidences are listed
    Then the link between individual evidences and the respective criteria must be precisely indicated
    And the mapping must support economic operators in their activity
