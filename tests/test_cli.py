def test_make_admin_from_existing_user(app, db_session, user):
    result = app.test_cli_runner().invoke(args=["make-admin", "tester@example.com"])

    assert result.exit_code == 0
    assert f"User {user.email} is now an admin." in result.output

    db_session.refresh(user)
    assert user.is_admin


def test_make_admin_normalizes_email(app, db_session, user):
    result = app.test_cli_runner().invoke(args=["make-admin", "  Tester@exAmple.COm  "])

    assert result.exit_code == 0
    assert f"User {user.email} is now an admin." in result.output

    db_session.refresh(user)
    assert user.is_admin


def test_make_admin_with_unknown_email_fails(app, db_session, user):
    result = app.test_cli_runner().invoke(args=["make-admin", "bademail@example.com"])

    assert result.exit_code != 0
    assert "User with email 'bademail@example.com' does not exist." in result.output

    db_session.refresh(user)
    assert not user.is_admin
