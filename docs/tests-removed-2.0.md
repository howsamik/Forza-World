# Tests removed while building 2.0

Each line: the test, and why it went. A test that described a page 2.0 does not have
(the 1.6 reading pages, the charcoal-and-sand look) went with the page. Where the behaviour
moved to a new page, the note says which new test covers it.

## Stage 1, 2026-12-01: the new front becomes the reading side

- `TestSeasonBoard.test_the_page_renders`: the 1.6 season page is gone; TestForzaWorld2 opens every season
- `TestSeasonResultsEntry.test_the_old_list_page_is_gone`: /results has been gone since 1.5 and its address now reads as a series name
- `TestPenalties.test_the_season_page_shows_the_tally_and_the_ban`: markup of the 1.6 season page; covered by TestForzaWorld2.test_penalty_points_and_bans_show_on_the_season
- `TestPenalties.test_the_next_season_warns_that_a_banned_driver_is_racing`: markup of the 1.6 season page; covered by TestForzaWorld2.test_penalty_points_and_bans_show_on_the_season
- `TestPenalties.test_an_empty_cell_reads_as_a_dns`: markup of the 1.6 season page
- `TestPenalties.test_the_scoring_widget_is_on_the_season_page`: the quick scoring form sat on the 1.6 season page; the same three settings are rule fields of the season form, and the handler keeps its own tests
- `TestPenalties.test_the_builder_only_shows_on_a_season_with_no_rounds`: the several-rounds-at-once builder sat on the 1.6 season page; the calendar on the season desk adds rounds row by row and covers it (TestCarryingTheGrid.test_the_desk_has_every_tool_of_the_season)
- `TestPenalties.test_a_catalogue_penalty_lights_the_badge`: markup of the 1.6 season page
- `TestPenalties.test_the_bans_chip_and_panel_are_never_out_of_step`: markup of the 1.6 season page; the tally and bans are checked on the new season page (TestForzaWorld2.test_penalty_points_and_bans_show_on_the_season)
- `TestPenalties.test_every_season_page_has_the_same_facts`: markup of the 1.6 season page
- `TestPenalties.test_a_points_only_penalty_names_itself_in_the_tooltip`: markup of the 1.6 season page
- `TestDriversListKeepsItsPlace.test_the_profile_passes_the_address_on`: the 1.6 driver profile is gone; the new driver page has one Edit link and no list position to carry
- `TestTheFlatTeamListIsGone.test_no_page_links_to_a_list_of_teams`: walked the 1.6 pages; the whole-app walk covers links
- `TestTheFlatTeamListIsGone.test_the_paddock_is_contracts_and_loans`: the 1.6 Paddock hub is gone; contracts and loans are one Workshop part
- `TestTheFlatTeamListIsGone.test_a_season_entry_lights_world_not_paddock`: the 1.6 side rail and its tones are gone
- `TestLineageProfileListsItsSeasons.test_every_season_entry_is_reachable_from_its_lineage`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_rows_sit_under_a_heading_per_championship`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_a_row_shows_the_name_entered_under_that_season`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_the_finish_is_the_merged_order`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_a_bare_season_keeps_every_column`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_an_unset_livery_is_drawn_unset`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_a_lineage_with_no_seasons_still_has_the_panel`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_the_panel_is_on_the_show_or_hide_shelf`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_each_spell_links_every_one_of_its_seasons`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_enter_a_season_starts_from_the_lineage`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestLineageProfileListsItsSeasons.test_a_new_panel_lands_beside_its_template_neighbour`: the 1.6 constructor profile is gone; its season table is the Workshop constructor page (TestTheWorkshop) and the reading page (TestForzaWorld2)
- `TestTheNewLookPilot.test_the_switch_turns_the_new_page_on_and_off`: the charcoal-and-sand look and its switch were dropped on 2026-11-30
- `TestTheNewLookPilot.test_the_switch_only_sends_you_back_inside_the_app`: the charcoal-and-sand look and its switch were dropped on 2026-11-30
- `TestTheNewLookPilot.test_a_column_per_season_and_one_line_per_person`: the charcoal-and-sand look and its switch were dropped on 2026-11-30
- `TestTheNewLookPilot.test_the_trophies_say_what_was_won`: the charcoal-and-sand look and its switch were dropped on 2026-11-30
- `TestListsInTheNewLook.test_the_drivers_list`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_every_moved_list_answers_in_the_new_look`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_the_season_page`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_the_homepage_stays_the_one_from_1_6`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_no_number_waits_for_the_count_up`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_the_profiles`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_every_form_takes_the_desk_layer`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_the_league_board_keeps_what_its_script_needs`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestListsInTheNewLook.test_a_seat_is_a_word_not_a_medal`: the charcoal-and-sand look was dropped on 2026-11-30
- `TestSeasonEntryPage.test_it_opens_on_whose_season_it_is`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_the_title_is_the_name_that_season_and_the_tab_says_which`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_the_walker_follows_the_lineage_in_its_championship`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_the_walker_keeps_both_controls_at_the_ends`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_every_season_of_the_lineage_is_a_chip_and_this_one_is_marked`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_the_place_is_the_merged_order_here_too`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_a_bare_entry_still_has_every_piece`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_an_unset_livery_is_not_painted_violet`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_credit_is_open_only_while_the_season_runs`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestSeasonEntryPage.test_sign_a_driver_opens_contracts_on_this_entry`: the 1.6 season entry page is gone; an entry is read on its constructor's page and edited in the Workshop
- `TestRegisteringASeasonEntry.test_the_season_page_enters_a_constructor`: the link sat on the 1.6 season page; entering a constructor starts from the season desk (TestCarryingTheGrid.test_the_desk_has_every_tool_of_the_season)
- `TestSpansLinkToTheLineage.test_a_drivers_multi_season_spell_links_the_lineage`: markup of the 1.6 driver and engine maker profiles
- `TestSpansLinkToTheLineage.test_a_manufacturer_counts_constructors_not_seasons`: markup of the 1.6 driver and engine maker profiles
- `TestCarryingTheGrid.test_an_empty_season_offers_the_whole_grid`: as above
- `TestCarryingTheGrid.test_once_the_grid_is_in_the_offer_is_gone`: as above
- `TestCarryingTheGrid.test_a_season_with_no_season_before_it_is_not_offered_one`: the offer sat on the 1.6 season page; it is on the season desk now (TestCarryingTheGrid.test_the_desk_offers_the_grid_until_it_is_in)
- `TestPenaltyPointsLastAYear.test_but_not_before_it_ends`: as above
- `TestPenaltyPointsLastAYear.test_a_two_season_ban_is_served_in_both`: as above
- `TestPenaltyPointsLastAYear.test_a_ban_can_run_past_the_seasons_that_exist`: markup of the 1.6 season page; the engine half of the rule is tested in the same class
- `TestPenaltyPointsLastAYear.test_the_page_says_how_long_and_that_they_are_wiped`: as above
- `TestPenaltyPointsLastAYear.test_the_season_page_shows_what_stands_and_where_it_came_from`: as above
- `TestPenaltyPointsLastAYear.test_the_ban_on_the_page_says_how_it_was_reached`: as above
- `TestPenaltyPointsLastAYear.test_a_page_without_it_reads_as_it_always_did`: as above
- `TestTheServedFiles.test_the_stylesheet_and_the_script_answer`: the 1.6 glossary carried the 1.6 stylesheet; TestForzaWorld2 checks the files the new front serves
- `TestSmallRepairs.test_no_medals_before_a_round_is_scored`: markup of the 1.6 season page
- `TestSmallRepairs.test_carry_is_offered_until_the_first_result_and_not_after`: as above
- `TestSmallRepairs.test_a_finished_season_never_offers_it`: the carry offer sat on the 1.6 season page; it is on the season desk now (TestCarryingTheGrid.test_the_offer_ends_with_the_first_result_and_a_finished_season_has_none)
- `TestEndingASeason.test_the_season_page_links_its_tools`: the 1.6 season page is gone; TestForzaWorld2 checks the Manage link of the new one
- `TestTheSuperWinRule.test_the_hub_counts_by_the_rule`: markup of the 1.6 series hub; the rule itself is tested in the same class
- `TestTheSuperWinRule.test_the_season_entry_names_its_rule`: markup of the 1.6 season entry page

## Stage 1, continued

- `TestCountryFilters.test_constructors_keep_every_country_on_offer`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestCountryFilters.test_constructors_search_and_country_together`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_a_span_per_run_per_championship`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_a_running_entry_is_linked_from_its_lineage`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_the_running_span_is_the_one_that_is_lit`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_a_lineage_that_never_entered_keeps_the_cell`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_search_finds_a_lineage_by_a_name_it_raced_under`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_search_finds_a_lineage_by_its_engines`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)
- `TestConstructorsListShowsWhereTheyRaced.test_on_the_grid_filters_and_says_so`: the 1.6 constructors list is gone; TestTheWorkshop covers the new list (spans, the grid filter, the find box)

## Stage 1, continued

- `TestDriversListKeepsItsPlace.test_every_nationality_stays_listed_while_one_is_chosen`: the country chips of the 1.6 list are gone; the find box reads the country, and a list narrowed by its address says so

## Stage 2, 2026-12-01: the entity forms rebuilt by hand

- `TestCountryFilters.test_manufacturer_countries_are_counted_before_the_filter`: the country panel of the 1.6 engine makers list is gone; the find box reads the country
- `TestCountryFilters.test_no_country_set_says_where_to_set_one`: as above

## Stage 4, 2026-12-01: what 2.0 no longer uses

- `TestStickyHeaders.test_the_pinned_table_header_sits_above_its_rows`: a rule of the 1.6 stylesheet, which is gone
- `TestLook2Tokens.test_every_token_is_in_the_stylesheet`: as above; TestTheLookOf2 checks the tokens of the 2.0 stylesheet
- `TestTheServedFiles.test_base_html_keeps_only_the_font_faces_inline`: base.html is gone; fw_base.html carries no style of its own
- `TestDesignTokens.test_the_block_reads_and_holds_what_the_rules_name`: DESIGN.md and its token sheet described the look dropped on 2026-11-30 and are not part of 2.0
- `TestDesignTokens.test_the_sheet_builds`: as above
- `TestSmallRepairs.test_a_linked_tile_and_a_tab_are_not_dressed_as_links`: a rule of the 1.6 stylesheet, which is gone
- `TestSmallRepairs.test_the_flag_list_can_leave_its_panel_and_is_opaque`: a rule of the 1.6 stylesheet, which is gone

## 3.0, after stage 8, 2026-12-06: the code only tests called

Sam's yes of 2026-12-06 removed from `app.py` the 1.6 reading-page functions only tests still
called (`franchise_chain`, `franchise_name_history`, `lineage_seasons`, `lineage_neighbours`,
`timeline_lanes`, `entry_key`), the four handlers no page posted to (the gallery uploads and
their delete, the several-rounds-at-once calendar builder, the quick scoring form with
`set_season_rule`, which only it used, and `add_contract`), and 1.6's newsroom builder
(`build_newsroom`, `_news_query`), which not even a test called. Their tests went with them.
The `gallery_image` table stays: it is data, and the schema does not change.

- `TestFranchiseLineage.test_chain_runs_from_oldest_ancestor_to_last_successor`, `test_chain_of_a_standalone_franchise_is_just_itself`, `test_chain_survives_a_parent_year`: `franchise_chain` fed the 1.6 profile; the constructor page draws the succession from `fw_data`, and `test_profile_prints_the_chain` still opens it
- `TestFranchiseLineage.test_name_history_collapses_consecutive_seasons`, `test_name_history_splits_on_a_rename`, `test_name_history_keeps_the_two_championships_apart`: `franchise_name_history` fed the 1.6 profile; the constructor page's names come from `fw_data`
- `TestTimelineLanes` (six tests): `timeline_lanes` and `entry_key` drew 1.6's timeline; 3.0's Timeline has its own tests
- `TestGalleries` (eight tests): the gallery uploads went with the galleries in 2.0; nothing posts to them. Its one-pixel PNG is now `ONE_PIXEL_PNG`, which the Paddock's upload tests use
- `TestPenalties.test_the_widget_saves_all_three`, `test_unticking_actually_clears`, `test_it_touches_nothing_else_on_the_season`, `test_the_switch_moves_the_standings_immediately`, `test_an_unknown_season_is_not_found`: the quick scoring form; the same three settings are rule fields of the season form, saved by `save_rule_values`, which also invalidates the standings
- `TestSavesWriteOnlyWhatWasChanged.test_a_switch_nobody_moved_is_not_written`, `test_a_switch_that_was_moved_is_written_and_put_back_follows_the_era`: the quick scoring form, as above
- `TestPenalties.test_it_numbers_the_rounds_in_the_order_given`, `test_blank_pickers_are_ignored`, `test_running_it_again_appends`, `test_a_circuit_that_does_not_exist_is_skipped`, `test_nothing_picked_creates_nothing`, `test_an_unknown_season_is_refused`: the calendar builder; the season desk's calendar (`save_season_calendar`) has its own tests
- `TestIFMALogic.test_priority_order_app_handling`: signed through `add_contract`; the market refuses a taken seat (`TestRaceControl.test_a_taken_seat_is_refused`)
- `TestSeasonEntryPage.test_a_contract_signed_from_an_entry_returns_to_it`: `add_contract`'s return address; the market returns to the team's seats
- `TestSeasonEntryPage.test_lineage_neighbours_skips_gaps_and_other_series`: `lineage_neighbours` fed the 1.6 season-entry page
- `TestLineageProfileListsItsSeasons.test_the_two_panels_count_podiums_the_same_way`: compared `franchise_entries` with `lineage_seasons`; the one panel left keeps the check as `test_a_top_three_finish_not_classified_is_no_podium`

Rewritten, not removed: `TestTheResultsScreen.test_signing_a_second_seat_says_so` signs through the market, which calls the same `sign_contract`; `TestRecordedFigures.test_years_order_by_their_number_not_their_id` keeps its eras and drops the name history.
