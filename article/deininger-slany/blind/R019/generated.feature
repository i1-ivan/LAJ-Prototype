Feature: Contract Notice Requirements
  As a contracting authority
  I want to ensure that contract notices include necessary information
  So that economic operators can understand the selection, qualification, and non-exclusion criteria

  Background:
    Given a contracting authority is publishing a contract notice

  Scenario: Contract notice includes selection, qualification, and non-exclusion criteria
    When a contracting authority publishes a contract notice
    Then the notice includes the selection, qualification, and non-exclusion criteria

  Scenario: Contract notice specifies required documentation or qualitative selection and exclusion criteria
    When a contracting authority publishes a contract notice
    Then the notice either specifies the documentation to be submitted by economic operators or the criteria of qualitative selection and exclusion

  Scenario: Criteria are consistent with directive 2004/18/EC
    Given a contracting authority has specified criteria in a contract notice
    Then the criteria are consistent with directive 2004/18/EC, Article 45

  Scenario: Criteria take into account countries that do not issue certain documents or certificates
    Given a contracting authority has specified criteria in a contract notice
    Then the criteria take into account that some countries do not issue certain documents or certificates

  Scenario: Link between individual evidences and respective criteria is precisely indicated and mapped
    Given a contracting authority has specified criteria in a contract notice
    Then the link between individual evidences and the respective criteria they may approve for is precisely indicated and mapped
