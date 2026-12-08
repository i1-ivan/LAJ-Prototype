Feature: Accessing and Sharing Repository Content

  Background:
    Given the repository contains research materials

  Scenario: Accessing a collection within the repository
    Given I am a faculty member
    When I search for a collection within the repository
    Then I can access the collection and its contents

  Scenario: Directing students to an item within the repository
    Given I am a faculty member
    And I have found an item within the repository
    When I share the link to the item with my students
    Then my students can access the item

  Scenario: Uploading data to the repository and associating it with a publication
    Given I am a Cornell faculty member
    And I have a publication and associated data
    When I upload the data to the repository and associate it with the publication
    Then the data is attributed to me along with the publication

  Scenario: Viewing upcoming reports and datasets
    Given I am a patron
    When I view the repository's upcoming content
    Then I can see which reports and datasets are scheduled for release

  Scenario: Selecting reports and datasets for email notifications
    Given I am a patron
    And I have selected reports and datasets to be notified about
    When new versions of the selected reports and datasets are available
    Then I receive an email notification about the new versions

  Scenario: Deselecting reports and datasets for email notifications
    Given I am a patron
    And I have previously selected reports and datasets to be notified about
    When I deselect the reports and datasets
    Then I no longer receive email notifications about new versions
