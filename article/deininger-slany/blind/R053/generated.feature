Feature: Public housing application management

  Scenario: Applicant applies for housing with household details
    Given an applicant has no active housing application
    When the applicant submits a housing application with household details
    Then an active housing application is created for the applicant
    And the application includes the declared household details

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted a housing application
    And the applicant is eligible for housing
    And the applicant has a priority higher than Applicant B
    And Applicant B is on the waiting list
    When the applicant is added to the waiting list
    Then the applicant is on the waiting list
    And the applicant is ranked ahead of Applicant B

  Scenario: Applicant cannot hold more than one active application
    Given an applicant has an active housing application
    When the applicant submits another housing application
    Then the additional housing application is not created
    And the applicant still has only one active housing application

  Scenario: Available unit is offered to the highest-priority eligible applicant
    Given an available housing unit exists
    And Applicant A is eligible for housing
    And Applicant B is eligible for housing
    And Applicant A has higher priority than Applicant B
    And Applicant A and Applicant B are on the waiting list
    When the available unit is offered
    Then the offer is made to Applicant A
    And the offer is not made to Applicant B

  Scenario: Ineligible applicant is not selected over an eligible applicant for an available unit
    Given an available housing unit exists
    And Applicant A is not eligible for housing
    And Applicant B is eligible for housing
    And Applicant A has higher priority than Applicant B
    And Applicant A and Applicant B are on the waiting list
    When the available unit is offered
    Then the offer is made to Applicant B
    And the offer is not made to Applicant A

  Scenario Outline: Applicant response to an offer is recorded
    Given an applicant has received an offer for an available housing unit
    When the applicant <response> the offer
    Then the offer response is recorded as "<recorded_response>"

    Examples:
      | response | recorded_response |
      | accepts  | accepted          |
      | refuses  | refused           |
