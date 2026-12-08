Feature: Public Housing Application

  Scenario: Applicant applies for housing and declares household details
    Given an applicant is on the housing application page
    When the applicant submits their application with household details
    Then the application should be successfully submitted

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted a valid application
    When the application is processed
    Then the applicant should be placed on the waiting list according to their priority

  Scenario: Preventing multiple active applications
    Given an applicant has an active application
    When the applicant attempts to submit a new application
    Then the system should prevent the submission and display an error message

  Scenario: Offering an available unit to the highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system identifies the highest-priority eligible applicant
    Then the system should offer the available unit to that applicant

  Scenario: Recording applicant's acceptance or refusal of an offer
    Given an applicant has received an offer for a housing unit
    When the applicant accepts the offer
    Then the system should record the acceptance
    And the applicant's status should be updated accordingly

    When the applicant refuses the offer
    Then the system should record the refusal
    And the applicant's status should be updated accordingly
