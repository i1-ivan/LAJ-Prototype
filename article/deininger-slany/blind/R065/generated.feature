Feature: Employment Services Centre
  As a user of the employment services platform
  I want to connect jobseekers with employers
  So that jobseekers can find work and employers can fill vacancies

  Scenario: A jobseeker registers with a CV
    Given I am a new jobseeker visiting the platform
    When I register with my details and upload a CV listing my skills
    Then my jobseeker account should be created
    And my skills should be associated with my profile

  Scenario: An employer posts a new vacancy
    Given I am a registered employer
    When I post a new vacancy with a description and a set of required skills
    Then the new vacancy should be listed on the platform with the required skills

  Scenario: A jobseeker is matched to a suitable vacancy
    Given a jobseeker has a profile with specific skills
    And an employer has posted a vacancy that requires at least one of those skills
    When the system matches jobseekers to vacancies
    Then the jobseeker should see the vacancy in their list of matched jobs

  Scenario: A jobseeker applies for a matched vacancy
    Given a jobseeker is viewing a vacancy that matches their skills
    When they apply for the vacancy
    Then their application should be submitted for that vacancy

  Scenario: An employer is notified of a new application
    Given a jobseeker has applied for a vacancy posted by an employer
    When the system processes the new application
    Then the employer should receive a notification for the new application
