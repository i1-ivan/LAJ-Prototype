Feature: Accessing and Sharing Repository Content

  Background:
    Given I am an authenticated user

  Scenario: Faculty accesses a collection to find materials
    Given I am a "faculty member"
    And a collection named "Quantum Physics Research" exists with research materials
    When I access the "Quantum Physics Research" collection
    Then I should see the list of research materials within it

  Scenario: Faculty gets a shareable link for a repository item
    Given I am a "faculty member"
    And I am viewing the item "Higgs Boson Discovery Data"
    When I request a direct link for the item
    Then I should be provided with a persistent, shareable link to "Higgs Boson Discovery Data"

Feature: Contributing Content to the Repository

  Scenario: Cornell faculty uploads data associated with a publication
    Given I am a "Cornell faculty member" and I am logged in
    And I have a publication titled "A Study of Gravitational Waves"
    When I upload a dataset named "LIGO Run 3 Data"
    And I associate it with the publication "A Study of Gravitational Waves"
    Then the dataset "LIGO Run 3 Data" should be available in the repository
    And it should be associated with the publication "A Study of Gravitational Waves"

Feature: Content Release Information and Notifications

  Scenario: Patron views the schedule for upcoming releases
    Given I am a patron
    And the following reports have scheduled release dates:
      | Title                  | Release Date |
      | Annual Economic Report | in 7 days    |
      | Climate Change Dataset | in 14 days   |
    When I view the upcoming release schedule
    Then I should see "Annual Economic Report" with its release date
    And I should see "Climate Change Dataset" with its release date

  Scenario: Patron subscribes to new version notifications for multiple items
    Given I am a patron and I am logged in
    And I am not subscribed to notifications for "Annual Economic Report" or "Quarterly Inflation Stats"
    When I select "Annual Economic Report" and "Quarterly Inflation Stats" and subscribe to new version notifications
    Then I should be subscribed to receive email notifications for new versions of those items

  Scenario: Patron unsubscribes from new version notifications
    Given I am a patron and I am logged in
    And I am subscribed to new version notifications for "Annual Economic Report"
    When I unsubscribe from new version notifications for "Annual Economic Report"
    Then I should no longer be subscribed to notifications for that item
