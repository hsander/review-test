import { Controller, Get, Post, Delete, Put, Body, Param, Query, HttpException } from '@nestjs/common';
import { UsersService } from './users.service';

@Controller('users')
export class UsersController {
  constructor(private readonly usersService: UsersService) {}

  @Post()
  createUser(@Body() body: any) {
    if (!body.name || !body.email || !body.password) {
      throw new HttpException('Missing required fields', 400);
    }

    const existing = this.usersService.findByEmail(body.email);
    if (existing) {
      throw new HttpException('Email already exists', 400);
    }

    const user = this.usersService.create(body.name, body.email, body.password, body.role);
    return user;
  }

  @Get()
  getUsers(@Query('search') search?: string) {
    if (search) {
      return this.usersService.searchUsers(search);
    }
    return this.usersService.findAll();
  }

  @Get(':id')
  getUser(@Param('id') id: string) {
    const user = this.usersService.findById(Number(id));
    if (!user) {
      throw new HttpException('User not found', 404);
    }
    return user;
  }

  @Put(':id')
  updateUser(@Param('id') id: string, @Body() body: any) {
    const user = this.usersService.update(Number(id), body);
    if (!user) {
      throw new HttpException('User not found', 404);
    }
    return user;
  }

  @Delete(':id')
  deleteUser(@Param('id') id: string) {
    const result = this.usersService.delete(Number(id));
    if (!result) {
      throw new HttpException('User not found', 404);
    }
    return { deleted: true };
  }
}
