class Divisor(object):
    def __init__(self):
        self.unique_string_list =""
        self.found = False
        # self.count = 0

    def find_match(self,dividend, divisor,count):
        for i in range(0,len(divisor)):
            print(f"i is {i}")
            i = count
            print(self.unique_string_list)
            print(f"length of divisor is {len(divisor)}")
            print(f"count is {count}")
            breakpoint()
            if divisor[i] in dividend and count == 0:
                print("are we entering this loop?")
                self.unique_string_list+=divisor[i]
                # print(len(divisor))
                print(count)
                count+=1
            elif divisor[i] not in dividend and count == 0:
                print(f"divisor is {divisor[i]} and dividend is {dividend}")
                print("entering right here?")
                count+=1

                # i+=1
            elif divisor[:count] in dividend and count!=0:
                print(f"count is {count} is")
                print(f"divisor-count is {divisor[:count]} and dividend is {dividend}")
                breakpoint()
                i = count
                print(i)
                if divisor[i] not in self.unique_string_list:
                    self.unique_string_list+=divisor[i]
                print(f"my string list is {self.unique_string_list}")
                print(f"count is {count}")
                print(f"length of divisor -1 is {len(divisor)-1}")
                my_var = len(divisor)-1
                if my_var == count:
                    self.found = True
                    break
                else:
                    print('does not match')
                count+=1

                if self.unique_string_list in dividend:
                    print(count)
                    print('entering loop again')
                    self.find_match(dividend, divisor,count=count)
            elif divisor[:count] not in dividend and count!=0:
                print(f"divisor is {divisor[i]} and dividend is {dividend}")
                print("entering here?")
                count+=1
                print(f"count is {count}")
                # i = count
                # print(count)
                # breakpoint()

            if self.found:
                break

    def find_gcd(self,str1, str2):
        count = 0
        my_string_match = ""
        temp_match = ""
        if len(str1) > len(str2):
            dividend = str1
            divisor = str2
        elif len(str1) < len(str2):
            dividend = str2
            divisor = str1
        else:
            dividend = str1
            divisor = str2
        self.find_match(dividend, divisor, count)
        
    # def find_match(dividend, divisor):
    #     unique_string_list = []
    #     count = 0
    #     for i in divisor:
    #         if i in dividend and count == 0:
    #             unique_string_list.append(i)
    #             count+=1
    #         elif i in dividend:
    #             unique_string_list.append(i)
    #             if unique_string_list[0] in dividend:
    #                 find_match(dividend, divisor)
                
            

        # if divisor in dividend:
        #     count_divisor = dividend.count(divisor)

            
        
    
            
    



obj = Divisor()
obj.find_gcd("CODE","LEET")