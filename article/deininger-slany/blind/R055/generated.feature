Feature: Access repository collections
  As a faculty member
  I want to access a collection within the repository
  So that I can obtain research materials

  Scenario: Faculty member browses a collection
    Given a collection exists within the repository
    When a faculty member accesses the collection
    Then the faculty member can view the research materials contained in the collection

Feature: Link to repository items
  As a faculty member
  I want to direct students to an item within the repository
  So that I can facilitate my teaching

  Scenario: Faculty member shares a direct link to an item
    Given an item exists within the repository
    When a faculty member obtains a link to the item
    And a student follows that link
    Then the student is taken directly to the referenced item

Feature: Data upload and publication attribution
  As a Cornell faculty member
  I want to upload data to the repository and associate it with a publication
  So that I receive attribution for my data as well as my publications

  Scenario: Faculty member uploads data and links it to a publication
    Given a Cornell faculty member has a publication registered in the repository
    When the faculty member uploads a dataset
    And associates the dataset with the publication
    Then the dataset is linked to the publication
    And the faculty member is recorded as the attributed contributor of both the dataset and the publication

Feature: Awareness of upcoming reports and datasets
  As a patron
  I want to know which reports/datasets are coming out when
  So that I can access the latest report/dataset

  Scenario: Patron views upcoming release information
    Given reports or datasets have scheduled release dates
    When a patron views the repository
    Then the patron can see the upcoming release dates for those reports/datasets

Feature: Email notification subscription for reports and datasets
  As a patron
  I want to select/deselect reports/datasets to be emailed
  So that I am notified when new versions are available

  Scenario: Patron subscribes to a single report/dataset for notifications
    Given a patron is viewing available reports/datasets
    When the patron selects a report/dataset to be emailed
    Then the patron is subscribed to receive email notifications when a new version of that report/dataset is available

  Scenario: Patron unsubscribes from a single report/dataset
    Given a patron is subscribed to email notifications for a report/dataset
    When the patron deselects that report/dataset
    Then the patron no longer receives email notifications for new versions of that report/dataset

  Scenario: Patron subscribes to multiple reports/datasets at once
    Given a patron is viewing available reports/datasets
    When the patron selects multiple reports/datasets to be emailed
    Then the patron is subscribed to receive email notifications for each selected report/dataset

  Scenario: Patron unsubscribes from multiple reports/datasets at once
    Given a patron is subscribed to email notifications for multiple reports/datasets
    When the patron deselects multiple reports/datasets
    Then the patron no longer receives email notifications for the deselected reports/datasets
