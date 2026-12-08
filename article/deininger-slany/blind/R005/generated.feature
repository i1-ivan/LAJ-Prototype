Feature: Repository Access and Management

  Scenario: Faculty member accesses a collection in the repository
    Given I am a faculty member
    When I access a collection within the repository
    Then I should be able to obtain research materials

  Scenario: Faculty member directs students to an item in the repository
    Given I am a faculty member
    When I direct students to an item within the repository
    Then I should be able to facilitate my teaching by providing a link to the content

  Scenario: Cornell faculty member uploads data to the repository
    Given I am a Cornell faculty member
    When I upload data to the repository and associate it with a publication
    Then I should receive attribution for my data as well as my publications

  Scenario: Patron views upcoming reports/datasets
    Given I am a patron
    When I view the repository
    Then I should be able to see which reports/datasets are coming out and when

  Scenario: Patron selects/deselects reports/datasets for email notifications
    Given I am a patron
    When I select/deselect reports/datasets to be emailed when new versions are available
    Then I should be able to manage my email notifications for multiple reports/datasets at once
