Feature: Repository access, attribution, and report/dataset updates

  Scenario: Faculty member accesses a repository collection
    Given a collection exists in the repository with research materials
    When a faculty member accesses the collection
    Then the research materials in the collection are available to the faculty member

  Scenario: Faculty member links students to a repository item
    Given an item exists in the repository
    When a faculty member obtains a link to the item
    Then the link identifies that repository item
    And a student using the link can access the item

  Scenario: Cornell faculty member uploads data and associates it with a publication
    Given a Cornell faculty member has data to upload
    And a publication is available for association in the repository
    When the Cornell faculty member uploads the data to the repository
    And associates the uploaded data with the publication
    Then the repository stores the uploaded data
    And the repository records the association between the uploaded data and the publication
    And the repository attributes the uploaded data to the Cornell faculty member

  Scenario: Patron views report and dataset release information
    Given reports and datasets in the repository have release dates
    When a patron requests report and dataset release information
    Then the patron can see which reports and datasets are coming out
    And the patron can see when each report and dataset is coming out

  Scenario: Patron accesses the latest available report or dataset
    Given a report or dataset has multiple versions in the repository
    And a latest version is available
    When a patron accesses the report or dataset
    Then the latest available version is available to the patron

  Scenario: Patron selects multiple reports and datasets for email notification
    Given reports and datasets are available for new-version email notification
    When a patron selects multiple reports and datasets for email notification at one time
    Then the selected reports and datasets are subscribed for that patron
    When new versions of the selected reports or datasets are available
    Then the patron receives email notifications for the new versions

  Scenario: Patron deselects multiple reports and datasets from email notification
    Given a patron is subscribed to multiple reports and datasets for new-version email notification
    When the patron deselects multiple subscribed reports and datasets at one time
    Then the deselected reports and datasets are no longer subscribed for that patron
    When new versions of the deselected reports or datasets are available
    Then the patron does not receive email notifications for those new versions
