Feature: Repository Access and Management for Faculty and Patrons

  Scenario: Faculty member accesses a collection within the repository
    Given I am a faculty member
    When I access a collection within the repository
    Then I should be able to obtain research materials

  Scenario: Faculty member directs students to an item within the repository
    Given I am a faculty member
    When I direct students to an item within the repository
    Then I should be able to facilitate my teaching by linking to content

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given I am a Cornell faculty member
    When I upload data to the repository
    And I associate it with a publication
    Then I should receive attribution for my data and publications

  Scenario: Patron checks release schedule of reports/datasets
    Given I am a patron
    When I want to know which reports/datasets are coming out
    Then I should be able to access the latest report/dataset release schedule

  Scenario: Patron selects/deselects reports/datasets for email notifications
    Given I am a patron
    When I select reports/datasets to be emailed
    And I deselect reports/datasets to be emailed
    Then I should be able to manage email notifications for new versions of reports/datasets
