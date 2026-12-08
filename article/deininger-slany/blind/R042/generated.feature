Feature: Public Housing Application

  Scenario: Applicant applies for housing and declares household details
    Given a person who does not have an active application
    When the person applies for housing and declares their household details
    Then an active application is created for the person
    And the declared household details are recorded on the application

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant with a submitted application
    And the applicant is determined to be eligible
    When the application is processed
    Then the applicant is placed on the waiting list
    And the applicant's position on the waiting list reflects their priority

  Scenario: Applicant is prevented from holding more than one active application
    Given an applicant who already holds an active application
    When the applicant attempts to submit another application
    Then the new application is rejected
    And the applicant continues to hold only one active application

  Scenario: An available unit is offered to the highest-priority eligible applicant
    Given a unit becomes available
    And there are eligible applicants on the waiting list
    When the unit is offered
    Then the offer is made to the highest-priority eligible applicant

  Scenario: Applicant accepts an offer
    Given an applicant has received an offer for an available unit
    When the applicant accepts the offer
    Then the applicant's acceptance of the offer is recorded

  Scenario: Applicant refuses an offer
    Given an applicant has received an offer for an available unit
    When the applicant refuses the offer
    Then the applicant's refusal of the offer is recorded
