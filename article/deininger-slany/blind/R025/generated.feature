Feature: Contract notice criteria and evidence requirements

  Background:
    Given a contracting authority is preparing a contract notice

  Scenario: A published contract notice includes required criteria categories
    Given the contract notice is to be published
    When the contracting authority publishes the contract notice
    Then the contract notice shall include selection criteria
    And the contract notice shall include qualification criteria
    And the contract notice shall include nonexclusion criteria

  Scenario: A contract notice specifies documentation to be submitted
    Given the contract notice specifies the documentation that economic operators have to submit
    When the contracting authority publishes the contract notice
    Then the contract notice satisfies the requirement to state how economic operators must demonstrate compliance

  Scenario: A contract notice specifies qualitative selection and exclusion criteria to be fulfilled
    Given the contract notice specifies the qualitative selection criteria that economic operators have to fulfil
    And the contract notice specifies the exclusion criteria that economic operators have to fulfil
    When the contracting authority publishes the contract notice
    Then the contract notice satisfies the requirement to state how economic operators must demonstrate compliance

  Scenario: A contract notice cannot be published without documentation or fulfilment criteria
    Given the contract notice does not specify the documentation that economic operators have to submit
    And the contract notice does not specify the qualitative selection criteria that economic operators have to fulfil
    And the contract notice does not specify the exclusion criteria that economic operators have to fulfil
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Personal situation criteria are consistent with Directive 2004/18/EC Article 45
    Given the contract notice contains criteria concerning the personal situation of a candidate or tenderer
    When the contracting authority publishes the contract notice
    Then those criteria shall be consistent with Directive 2004/18/EC Article 45

  Scenario: A contract notice with criteria inconsistent with Directive 2004/18/EC Article 45 is rejected
    Given the contract notice contains criteria concerning the personal situation of a candidate or tenderer
    And those criteria are not consistent with Directive 2004/18/EC Article 45
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Evidence requirements take account of countries that do not issue documents or certificates
    Given the contract notice requires a document or certificate as evidence
    And a country does not issue that document or certificate
    When the evidence requirement is defined for that country
    Then the requirement shall indicate that the document or certificate is not issued by that country

  Scenario: Each individual evidence is mapped to the criteria it supports
    Given the contract notice defines individual evidences
    And the contract notice defines selection, qualification, or nonexclusion criteria
    When the contracting authority publishes the contract notice
    Then each individual evidence shall be precisely mapped to the criteria it may approve

  Scenario: A contract notice with unmapped evidence is rejected
    Given the contract notice defines an individual evidence
    And that evidence is not mapped to any criterion it may approve
    When the contracting authority attempts to publish the contract notice
    Then the contract notice shall be rejected for publication

  Scenario: Contract notice requirements do not depend on a VCD concept
    Given no VCD concept exists in the approved requirements
    When the contracting authority prepares or publishes a contract notice
    Then the contract notice requirements shall be expressed without relying on a VCD concept
