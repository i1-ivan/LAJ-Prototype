Feature: Public Housing Application Management

  Scenario: Applicant applies for housing and declares household details
    Given an applicant wants to apply for housing
    When the applicant submits their application
    Then the application should include household details

  Scenario: Place eligible applicant on the waiting list by priority
    Given an applicant has submitted a housing application
    And the applicant is eligible
    When the application is processed
    Then the applicant should be placed on the waiting list by priority

  Scenario: Prevent applicant from holding more than one active application
    Given an applicant has an active housing application
    When the applicant attempts to submit another application
    Then the system should prevent the submission of the new application

  Scenario: Offer available unit to highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system selects an applicant for the unit
    Then the unit should be offered to the highest-priority eligible applicant

  Scenario: Record applicant's acceptance or refusal of an offer
    Given an applicant has been offered a housing unit
    When the applicant responds to the offer
    Then the system should record the applicant's acceptance or refusal of the offer
