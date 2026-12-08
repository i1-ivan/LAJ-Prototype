Feature: Employment Services Centre Functionalities

  Scenario: Jobseeker registers and uploads a curriculum vitae
    Given a jobseeker is on the registration page
    When the jobseeker registers with valid details
    And uploads a curriculum vitae
    Then the jobseeker's account is created
    And the curriculum vitae is stored in the system

  Scenario: Employer posts a vacancy with required skills
    Given an employer is logged into the system
    When the employer posts a new vacancy
    And specifies the required skills for the vacancy
    Then the vacancy is listed in the system with the specified skills

  Scenario: Match jobseekers to vacancies based on declared skills
    Given there are jobseekers with declared skills in the system
    And there are vacancies with required skills in the system
    When the system processes the jobseeker and vacancy data
    Then jobseekers are matched to vacancies based on their declared skills

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker is matched to a vacancy
    When the jobseeker applies to the matched vacancy
    Then the application is submitted to the employer

  Scenario: Notify employer of a new application
    Given an employer has a vacancy posted in the system
    And a jobseeker applies to the vacancy
    When the application is received by the system
    Then the employer is notified of the new application
