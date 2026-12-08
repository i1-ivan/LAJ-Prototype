Feature: Access a collection within the repository
  As a faculty member
  I want to access a collection within the repository
  So that I can obtain research materials

  Scenario: Faculty member accesses a collection to obtain research materials
    Given a faculty member is authenticated in the repository
    And a collection of research materials exists
    When the faculty member opens the collection
    Then the research materials within the collection are available to the faculty member

Feature: Link to a repository item for teaching
  As a faculty member
  I want to direct students to an item within the repository
  So that I can facilitate my teaching

  Scenario: Faculty member obtains a link to a repository item
    Given a faculty member is authenticated in the repository
    And an item exists within the repository
    When the faculty member requests a link to the item
    Then a shareable link to the item is provided

  Scenario: Student accesses an item via the provided link
    Given a shareable link to a repository item has been provided to students
    When a student follows the link
    Then the student is directed to the item within the repository

Feature: Upload data and associate it with a publication
  As a Cornell faculty member
  I want to upload data to the repository and associate it with a publication
  So that I receive attribution for my data as well as my publications

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given a Cornell faculty member is authenticated in the repository
    And a publication exists in the repository
    When the faculty member uploads a dataset
    And the faculty member associates the dataset with the publication
    Then the dataset is linked to the publication
    And the faculty member is attributed for the dataset
    And the faculty member is attributed for the publication

Feature: Notification of upcoming reports and datasets
  As a patron
  I want to know which reports and datasets are coming out when
  So that I can access the latest report or dataset

  Scenario: Patron views the release schedule of reports and datasets
    Given a patron is viewing the repository
    And reports and datasets have scheduled release dates
    When the patron views the release information
    Then the patron sees which reports and datasets are coming out and when

Feature: Manage email subscriptions for report and dataset updates
  As a patron
  I want to select and deselect reports and datasets to be emailed
  So that I am notified when new versions are available

  Scenario: Patron selects a single report or dataset for email notifications
    Given a patron is viewing available reports and datasets
    When the patron selects a report or dataset for email notifications
    Then the patron is subscribed to email notifications for that report or dataset

  Scenario: Patron selects multiple reports or datasets at one time for email notifications
    Given a patron is viewing available reports and datasets
    When the patron selects multiple reports and datasets for email notifications at one time
    Then the patron is subscribed to email notifications for all selected reports and datasets

  Scenario: Patron deselects a report or dataset from email notifications
    Given a patron is subscribed to email notifications for a report or dataset
    When the patron deselects the report or dataset
    Then the patron is unsubscribed from email notifications for that report or dataset

  Scenario: Patron is emailed when a new version becomes available
    Given a patron is subscribed to email notifications for a report or dataset
    When a new version of the report or dataset becomes available
    Then the patron receives an email notification about the new version
