Feature: Contract Notice Publication and Criteria Specification

  Scenario: Publishing a contract notice with criteria
    Given a contracting authority is preparing to publish a contract notice
    When the contract notice is published
    Then it shall include the selection, qualification, and non-exclusion criteria

  Scenario: Specifying documentation or criteria for economic operators
    Given a contracting authority is defining requirements for economic operators
    When specifying the requirements
    Then the authority must either specify the documentation to be submitted by the economic operator
    And the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator

  Scenario: Consistency with directive 2004/18/EC
    Given a contracting authority is setting criteria for economic operators
    When defining the criteria
    Then the criteria must be consistent with directive 2004/18/EC, Article 45

  Scenario: Consideration of document issuance by countries
    Given a contracting authority is specifying documentation requirements
    When considering the issuance of documents or certificates
    Then it must be taken into account that some countries do not issue such documents or certificates

  Scenario: Mapping evidences to criteria
    Given a contracting authority has defined criteria and evidences
    When linking individual evidences to criteria
    Then the link between individual evidences and the respective criteria must be precisely indicated and mapped
    And this mapping should support economic operators in their activity
