        data = response.data
        assert response.status_code == 200, response.content
        assert len(data) == 2