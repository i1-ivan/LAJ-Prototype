Feature: Public Housing Application

  Background:
    Given the public housing application system is available

  Scenario: Applicant applies for housing and declares household details
    Given an applicant with valid identification
    When the applicant submits a housing application including household details
    Then the application is recorded with the declared household details

  Scenario: Eligible applicant is placed on the waiting list by priority
    Given an applicant has submitted an application and been determined eligible
    When the eligibility determination is confirmed
    Then the applicant is placed on the waiting list
    And the applicant's position on the waiting list reflects their priority ranking

  Scenario: Applicant is prevented from holding more than one active application
    Given an applicant already has an active application
    When the applicant attempts to submit a new application
    Then the new application is rejected
    And the existing active application remains unaffected

  Scenario: Available unit is offered to the highest-priority eligible applicant
    Given a unit becomes available
    And there are eligible applicants on the waiting list
    When the system selects an applicant to receive an offer
    Then the offer is made to the highest-priority eligible applicant on the waiting list

  Scenario: Applicant accepts an offer
    Given an applicant has received an offer for an available unit
    When the applicant accepts the offer
    Then the acceptance is recorded against the applicant's application

  Scenario: Applicant refuses an offer
    Given an applicant has received an offer for an available unit
    When the applicant refuses the offer
    Then the refusal is recorded against the applicant's application
