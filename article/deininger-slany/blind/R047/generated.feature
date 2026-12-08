Feature: Employment Services Centre

  Background:
    Given a jobseeker is on the registration page
    And an employer is on the vacancy posting page

  Scenario: Jobseeker registers and uploads a curriculum vitae
    When the jobseeker registers with their personal information
    And uploads their curriculum vitae
    Then the jobseeker should be successfully registered

  Scenario: Employer posts a vacancy with required skills
    When the employer posts a vacancy
    And specifies the required skills for the vacancy
    Then the vacancy should be successfully posted

  Scenario: Match jobseekers to vacancies based on declared skills
    Given a jobseeker with declared skills exists
    And a vacancy with matching required skills exists
    When the system processes the jobseekers and vacancies
    Then the jobseeker should be matched to the vacancy

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application should be successfully submitted

  Scenario: Notify employer when a new application is received
    Given an employer has posted a vacancy
    And a jobseeker has applied to that vacancy
    When the application is received
    Then the employer should be notified of the new application
