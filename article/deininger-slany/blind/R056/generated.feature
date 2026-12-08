Feature: Contract Notice Criteria Management
  As a contracting authority, I need to define and publish clear, compliant, and complete criteria in a contract notice, so that economic operators understand the requirements.

  Background:
    Given a contracting authority user is logged into the system

  Scenario: Publishing a contract notice with all required criteria types
    Given the authority is creating a new contract notice
    When the authority includes selection, qualification, and non-exclusion criteria
    And the authority publishes the contract notice
    Then the published notice must contain the selection criteria
    And the published notice must contain the qualification criteria
    And the published notice must contain the non-exclusion criteria

  Scenario Outline: Specifying fulfillment requirements for economic operators
    Given the authority is defining requirements for a contract notice
    When the authority specifies <RequirementType>
    And the authority publishes the notice
    Then the published notice must clearly list the specified <RequirementType> for the economic operator

    Examples:
      | RequirementType                                                    |
      | the documentation to be submitted                                  |
      | the qualitative selection and exclusion criteria to be fulfilled   |

  Scenario: Ensuring criteria are compliant with directives
    Given the authority is defining criteria for a contract notice
    When the authority adds a criterion concerning the personal situation of a tenderer
    Then the system must validate that the criterion is consistent with directive 2004/18/EC, Article 45

  Scenario: Mapping evidence to criteria for clarity
    Given the authority has defined a set of criteria for a contract notice
    When the authority maps specific evidence types to each criterion
    And the contract notice is published
    Then an economic operator viewing the notice can see the precise mapping between each criterion and the evidence required to fulfill it

  Scenario: Accommodating criteria where official documents are unavailable
    Given the authority is defining a criterion that requires a certificate not issued in all countries
    When the authority adds this criterion to the contract notice
    Then the system must allow the authority to specify that alternative forms of evidence are acceptable
