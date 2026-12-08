Feature: Repository Access and Data Management

  Background:
    Given I am a faculty member
    And I am logged into the repository

  Scenario: Accessing research materials
    When I access the collection within the repository
    Then I should be able to obtain research materials

  Scenario: Directing students to repository items
    When I select an item within the repository
    Then I should be able to obtain a link to that item
    And I can share the link with my students

  Scenario: Uploading data associated with a publication
    When I upload data to the repository
    And I associate the data with a publication
    Then I should receive attribution for both the data and the publication

  Background:
    Given I am a patron
    And I am logged into the repository

  Scenario: Accessing latest reports and datasets
    When I check for upcoming reports and datasets
    Then I should be informed of their release dates

  Scenario: Selecting reports and datasets for email notifications
    When I select multiple reports and datasets to be emailed
    And I confirm my selection
    Then I should receive email notifications when new versions are available for those selected items
