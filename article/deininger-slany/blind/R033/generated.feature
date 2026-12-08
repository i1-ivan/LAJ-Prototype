Feature: Public Housing Application

  Scenario: Apply for housing and declare household details
    Given an applicant is accessing the system
    When the applicant submits an application with household details
    Then the application is successfully recorded in the system

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted an application
    And the applicant is eligible for housing
    When the application is processed
    Then the applicant is placed on the waiting list in order of priority

  Scenario: Prevent an applicant from holding more than one active application
    Given an applicant has an active application in the system
    When the applicant attempts to submit another application
    Then the system prevents the new application from being recorded

  Scenario: Offer an available unit to the highest-priority eligible applicant
    Given there is an available housing unit
    And there are eligible applicants on the waiting list
    When the system checks for available units
    Then the available unit is offered to the highest-priority eligible applicant

  Scenario: Record the applicant's acceptance or refusal of an offer
    Given an applicant has been offered a housing unit
    When the applicant responds to the offer with acceptance or refusal
    Then the applicant's response is recorded in the system
