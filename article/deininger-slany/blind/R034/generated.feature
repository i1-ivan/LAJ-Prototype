Feature: Virtual Company Dossier (VCD) concept and contract notice criteria

  Scenario: Acknowledge that the VCD concept does not yet exist
    Given the current procurement landscape is assessed
    When the availability of a VCD concept is evaluated
    Then it shall be noted that such a VCD concept does not currently exist

  Scenario: Contract notice includes required criteria
    Given a contracting authority prepares a contract notice
    When the contracting authority publishes the contract notice
    Then the notice shall include the selection criteria
    And the notice shall include the qualification criteria
    And the notice shall include the non-exclusion criteria

  Scenario: Contracting authority specifies documentation to be submitted
    Given a contracting authority defines the requirements for economic operators
    When the contracting authority chooses to specify required documentation
    Then the contracting authority shall specify the documentation that has to be submitted by the economic operator

  Scenario: Contracting authority specifies qualitative selection and exclusion criteria
    Given a contracting authority defines the requirements for economic operators
    When the contracting authority chooses to specify qualitative criteria
    Then the contracting authority shall specify the criteria of qualitative selection and exclusion that have to be fulfilled by the economic operator

  Scenario: Criteria comply with Directive 2004/18/EC
    Given the contracting authority defines selection and exclusion criteria
    When the criteria are validated against the applicable legislation
    Then the criteria shall be consistent with Directive 2004/18/EC
    And the criteria shall account for Article 45 regarding the personal situation of the candidate or tenderer

  Scenario: Account for countries that do not issue required documents or certificates
    Given an economic operator is located in a country that does not issue a required document or certificate
    When the required evidence is requested
    Then the process shall take into account that such documents or certificates cannot be provided

  Scenario: Map individual evidences to the criteria they may satisfy
    Given individual evidences and their respective criteria are defined
    When the relationship between evidences and criteria is established
    Then the link between each individual evidence and the criteria it may approve for shall be precisely indicated and mapped
    And the mapping shall support economic operators in their activity
