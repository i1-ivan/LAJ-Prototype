Feature: Public Housing Application Management

  Scenario: Submit housing application with household details
    Given an applicant is not currently in the system
    When the applicant submits a housing application with valid household details
    Then the application should be recorded with all provided details
    And the applicant should be marked as not holding an active application

  Scenario: Process eligible applicant for waiting list
    Given an applicant has submitted a valid housing application
    And the applicant meets all eligibility criteria
    When the application is processed
    Then the applicant should be added to the waiting list
    And their priority should be calculated and recorded

  Scenario: Prevent multiple active applications
    Given an applicant already has an active housing application
    When the same applicant attempts to submit another application
    Then the system should reject the new application
    And notify the applicant about their existing active application

  Scenario: Offer available housing unit
    Given there is an available housing unit
    And there are applicants on the waiting list
    When the system processes housing offers
    Then the highest-priority eligible applicant should be selected
    And an offer should be recorded for the selected applicant
    And the applicant's waiting list status should be updated

  Scenario: Record applicant's response to offer
    Given an applicant has been made a housing offer
    When the applicant submits their response (acceptance or refusal)
    Then the system should record the response
    And update the application status accordingly
    And update the unit availability if accepted
