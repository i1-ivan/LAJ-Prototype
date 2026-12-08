Feature: Jobseeker registration and CV upload
  As a jobseeker
  I want to register and upload my curriculum vitae
  So that I can be considered for vacancies

  Scenario: Jobseeker registers and uploads a CV
    Given a person is not yet registered as a jobseeker
    When they register as a jobseeker
    And they upload a curriculum vitae
    Then their jobseeker account is created
    And the curriculum vitae is stored against their account

Feature: Employer vacancy posting
  As an employer
  I want to post a vacancy with required skills
  So that suitable jobseekers can be matched

  Scenario: Employer posts a vacancy with required skills
    Given a registered employer
    When the employer posts a vacancy specifying the required skills
    Then the vacancy is published
    And the required skills are recorded against the vacancy

Feature: Matching jobseekers to vacancies
  As the system
  I want to match jobseekers to vacancies based on declared skills
  So that jobseekers see relevant opportunities

  Scenario: Jobseeker is matched to a vacancy with overlapping skills
    Given a jobseeker with declared skills
    And a vacancy whose required skills overlap the jobseeker's declared skills
    When matching is performed
    Then the vacancy is presented to the jobseeker as a match

  Scenario: Jobseeker is not matched to a vacancy without overlapping skills
    Given a jobseeker with declared skills
    And a vacancy whose required skills do not overlap the jobseeker's declared skills
    When matching is performed
    Then the vacancy is not presented to the jobseeker as a match

Feature: Applying to a matched vacancy
  As a jobseeker
  I want to apply to a matched vacancy
  So that I can be considered for the role

  Scenario: Jobseeker applies to a matched vacancy
    Given a jobseeker who has been matched to a vacancy
    When the jobseeker applies to that vacancy
    Then the application is recorded against the vacancy

Feature: Employer notification of new applications
  As an employer
  I want to be notified when a new application is received
  So that I can review applicants promptly

  Scenario: Employer is notified of a new application
    Given a vacancy posted by an employer
    When a jobseeker submits an application to that vacancy
    Then the employer is notified that a new application has been received
