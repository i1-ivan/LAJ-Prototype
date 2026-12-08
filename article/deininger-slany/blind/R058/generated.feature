Feature: Employment Services Centre

  Scenario: Jobseeker Registration and CV Upload
    Given a jobseeker is not registered
    When the jobseeker registers and uploads a curriculum vitae
    Then the jobseeker's profile is created with the uploaded CV

  Scenario: Employer Posts a Vacancy
    Given an employer is logged in
    When the employer posts a vacancy with required skills
    Then the vacancy is published with the specified skills

  Scenario: Matching Jobseekers to Vacancies
    Given there are jobseekers with declared skills
    And there are vacancies with required skills
    When the system matches jobseekers to vacancies
    Then jobseekers are matched to vacancies based on their declared skills

  Scenario: Jobseeker Applies to a Matched Vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application is recorded for the vacancy

  Scenario: Employer Notification of New Application
    Given an employer has posted a vacancy
    And a jobseeker has applied to the vacancy
    When the system processes the application
    Then the employer is notified of the new application
