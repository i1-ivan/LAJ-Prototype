Feature: Dataset Depositing and Maintenance

  Scenario: Deposit datasets through web interface
    Given I am an authenticated depositor
    When I access the depositing interface
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And I should not need to install additional software

  Scenario: Experience familiar university interface
    Given I am accessing the depositing system
    Then the interface should follow university design standards
    And the interface should integrate with other university systems seamlessly

  Scenario: Deposit datasets through Pure
    Given I am an authenticated Pure user
    When I navigate to the dataset depositing section
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And all functionality should be available within Pure

  Scenario: Deposit datasets through Virtual Research Environments
    Given I am working within my preferred Virtual Research Environment
    When I access the dataset depositing functionality
    Then I should be able to deposit new datasets
    And I should be able to maintain existing datasets
    And no additional tools should be required

  Scenario: Deposit existing files without conversion
    Given I have files ready for deposit
    When I initiate the deposit process
    Then I should be able to deposit the files in their current format
    And I should not be required to convert file formats
    And I should not be required to validate file versions
