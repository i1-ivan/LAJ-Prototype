Feature: Employment Services Centre

  As a jobseeker or employer
  I want to use the employment services centre
  So that I can find employment or hire employees

  Background:
    Given the employment services centre is available

  Scenario: Jobseeker registration and CV upload
    Given a jobseeker is not registered
    When the jobseeker registers and uploads a curriculum vitae
    Then the jobseeker's registration is successful
    And the curriculum vitae is uploaded successfully

  Scenario: Employer posting a vacancy
    Given an employer is registered
    When the employer posts a vacancy with required skills
    Then the vacancy is posted successfully
    And the required skills are associated with the vacancy

  Scenario: Matching jobseekers to vacancies
    Given a jobseeker has registered and uploaded a curriculum vitae
    And an employer has posted a vacancy with required skills
    When the system matches jobseekers to vacancies
    Then the jobseeker is matched to the vacancy based on declared skills

  Scenario: Jobseeker applying to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the vacancy
    Then the jobseeker's application is received successfully

  Scenario: Notifying employer of new application
    Given a jobseeker has applied to a vacancy
    When the system notifies the employer
    Then the employer is notified of the new application
