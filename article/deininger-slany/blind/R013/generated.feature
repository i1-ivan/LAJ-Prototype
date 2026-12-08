Feature: Public Housing Application Management
  As a housing authority, I want to manage housing applications
  so that eligible applicants can be placed on a waiting list and offered housing units fairly.

  Scenario: Submitting a new housing application
    Given an individual is not on the housing waiting list
    When they apply for housing with their household details
    Then their application should be successfully submitted for processing

  Scenario: Placing an eligible applicant on the waiting list
    Given an applicant has submitted an application with details that meet eligibility criteria
    When their application is processed
    Then they should be placed on the waiting list according to their calculated priority

  Scenario: Attempting to submit a duplicate application
    Given an applicant already has an active application on the waiting list
    When they attempt to submit a new application
    Then the system should reject the new application
    And notify them that they already have an active application

  Scenario: Offering a unit to the highest-priority applicant
    Given a housing unit has become available
    And there are multiple eligible applicants on the waiting list
    When the system searches for a recipient for the available unit
    Then an offer should be made to the applicant with the highest priority

  Scenario: Applicant accepts a housing offer
    Given an applicant has been offered a housing unit
    When they formally accept the offer
    Then their acceptance should be recorded against their application
    And their application should be considered fulfilled and removed from the active waiting list

  Scenario: Applicant refuses a housing offer
    Given an applicant has been offered a housing unit
    When they formally refuse the offer
    Then their refusal should be recorded against their application
    And the system should proceed to offer the unit to the next applicant on the waiting list
