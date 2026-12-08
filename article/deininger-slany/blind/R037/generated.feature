Feature: Employment Services Centre

  Background:
    Given the employment services platform is available

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given a person wants to use the employment services platform as a jobseeker
    When they register an account and upload their curriculum vitae
    Then the jobseeker account is created
    And the curriculum vitae is stored against the jobseeker's profile

  Scenario: Employer posts a vacancy with required skills
    Given an employer is registered on the platform
    When the employer posts a vacancy specifying the required skills
    Then the vacancy is published
    And the vacancy record includes the specified required skills

  Scenario: Jobseeker is matched to a vacancy based on declared skills
    Given a jobseeker has declared their skills
    And a vacancy exists requiring skills that overlap with the jobseeker's declared skills
    When the matching process is run
    Then the jobseeker is presented as a match for that vacancy

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker has been matched to a vacancy
    When the jobseeker applies to that vacancy
    Then the application is recorded against the vacancy
    And the application is associated with the jobseeker's profile

  Scenario: Employer is notified of a new application
    Given a jobseeker has submitted an application to an employer's vacancy
    When the application is received by the platform
    Then the employer is notified of the new application
